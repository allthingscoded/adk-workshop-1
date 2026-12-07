# SOP-003: Quality Defect Escalation & Batch Quarantine Policy

**Document ID:** SOP-003  
**Effective Date:** 2026-02-01  
**Applies To:** All Production Lines (`LINE-1` through `LINE-4`)  
**Owner:** Quality Assurance & Operations Optimisation Team

---

## 1. Defect Rate Thresholds & Escalation Matrix

Defect Rate is calculated per batch as: `(defect_units / batch_units) * 100%`.

| Tier | Batch Defect Rate | Escalation Owner | Required Action |
| :--- | :---: | :--- | :--- |
| **Tier 1 (Normal)** | `< 2.5%` | Line Operator | Standard statistical process control (SPC) sampling every 50 units. |
| **Tier 2 (Line Hold)** | `2.5% – 4.9%` | Shift Supervisor + Quality Technician | Pause line, perform 100% visual/CMM inspection of current batch, and log root cause. |
| **Tier 3 (Critical Hold)** | `>= 5.0%` | QA Manager + Maintenance Lead | **Immediate Line Hold & Red-Bin Quarantine** of the entire batch plus the preceding batch. Mandatory Corrective and Preventive Action (CAPA) report within 24 hours. |

---

## 2. Quarantine & Disposition Procedure
1. Tag all suspect pallets with **RED QUARANTINE** labels including `batch_id`, `machine_id`, and `work_order_id`.
2. Move quarantined parts to the locked QA Hold cage within 30 minutes.
3. For hydraulic press burrs or dimensional drift (e.g., `PRESS-04`), verify die alignment and hydraulic pressure stability before running a 20-piece First Article Inspection (FAI) sample.
4. Resume production only after the Quality Technician signs off on a **0-defect** 20-piece FAI run.
