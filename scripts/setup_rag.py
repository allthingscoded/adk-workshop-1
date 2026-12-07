#!/usr/bin/env python3
"""Uploads sample AIMfg SOP documents to GCS and builds a Vertex AI RAG Corpus."""

import os
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import storage
import vertexai
from vertexai import rag

REPO_ROOT = Path(__file__).resolve().parent.parent
RAG_DOCS_DIR = REPO_ROOT / "data" / "rag_docs"
ENV_FILE = REPO_ROOT / ".env"

load_dotenv(ENV_FILE)


def ensure_bucket(storage_client: storage.Client, bucket_name: str, location: str) -> storage.Bucket:
    bucket = storage_client.lookup_bucket(bucket_name)
    if bucket is None:
        print(f"Creating GCS bucket gs://{bucket_name} in {location}...")
        bucket = storage_client.create_bucket(bucket_name, location=location)
    else:
        print(f"Using existing GCS bucket gs://{bucket_name}")
    return bucket


def upload_sop_docs(bucket: storage.Bucket) -> list[str]:
    gcs_uris: list[str] = []
    for doc_path in sorted(RAG_DOCS_DIR.glob("*.md")):
        blob_name = f"rag_docs/{doc_path.name}"
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(str(doc_path), content_type="text/markdown")
        uri = f"gs://{bucket.name}/{blob_name}"
        print(f"  Uploaded {doc_path.name} -> {uri}")
        gcs_uris.append(uri)
    return gcs_uris


def upsert_env_var(key: str, value: str) -> None:
    lines: list[str] = []
    found = False
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            if line.startswith(f"{key}="):
                lines.append(f'{key}="{value}"')
                found = True
            else:
                lines.append(line)
    if not found:
        lines.append(f'{key}="{value}"')
    ENV_FILE.write_text("\n".join(lines) + "\n")


def main() -> None:
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    raw_loc = os.environ.get("VERTEX_REGION") or os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    location = "us-central1" if raw_loc == "global" else raw_loc
    if not project_id or project_id == "your-gcp-project-id":
        raise SystemExit("Please set GOOGLE_CLOUD_PROJECT in .env before running setup_rag.py")

    staging_bucket = os.environ.get("STAGING_BUCKET", f"gs://{project_id}-aimfg-workshop")
    bucket_name = staging_bucket.replace("gs://", "").split("/")[0]

    storage_client = storage.Client(project=project_id)
    bucket = ensure_bucket(storage_client, bucket_name, location)
    gcs_uris = upload_sop_docs(bucket)

    print(f"\nInitializing Vertex AI RAG Engine in {project_id} ({location})...")
    vertexai.init(project=project_id, location=location)

    corpus_display_name = "aimfg-shopfloor-sops"
    existing = [c for c in rag.list_corpora() if c.display_name == corpus_display_name]
    if existing:
        corpus = existing[0]
        print(f"Found existing RAG Corpus: {corpus.name}")
    else:
        embedding_config = rag.RagEmbeddingModelConfig(
            vertex_prediction_endpoint=rag.VertexPredictionEndpoint(
                publisher_model="publishers/google/models/text-embedding-005"
            )
        )
        corpus = rag.create_corpus(
            display_name=corpus_display_name,
            description="AIMfg Smart Factory SOPs: CNC Vibration, LOTO Safety, and Quality Escalation",
            backend_config=rag.RagVectorDbConfig(
                rag_embedding_model_config=embedding_config
            ),
        )
        print(f"Created RAG Corpus: {corpus.name}")

    print("Importing SOP documents into RAG Corpus...")
    transformation_config = rag.TransformationConfig(
        chunking_config=rag.ChunkingConfig(chunk_size=512, chunk_overlap=100)
    )
    import_result = rag.import_files(
        corpus_name=corpus.name,
        paths=gcs_uris,
        transformation_config=transformation_config,
        max_embedding_requests_per_min=1000,
    )
    print(f"Import complete: {import_result}")

    upsert_env_var("RAG_CORPUS_RESOURCE_NAME", corpus.name)
    upsert_env_var("STAGING_BUCKET", f"gs://{bucket_name}")
    print(f"\nUpdated {ENV_FILE} with RAG_CORPUS_RESOURCE_NAME={corpus.name}")


if __name__ == "__main__":
    main()
