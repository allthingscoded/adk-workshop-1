-- Reference BigQuery DDL for AIMfg Smart Factory Workshop
-- Loaded automatically via scripts/setup_bigquery.sh

CREATE SCHEMA IF NOT EXISTS `${PROJECT_ID}.aimfg_shopfloor`
OPTIONS (
  location = "US",
  description = "Sample smart-factory telemetry and maintenance logs for AIMfg Multi-Agent Workshop"
);

CREATE OR REPLACE TABLE `${PROJECT_ID}.aimfg_shopfloor.machine_telemetry` (
  event_timestamp TIMESTAMP,
  plant_zone STRING,
  line_id STRING,
  machine_id STRING,
  machine_type STRING,
  vibration_mm_s FLOAT64,
  spindle_temp_c FLOAT64,
  rpm INT64,
  batch_units INT64,
  defect_units INT64,
  alert_status STRING
);

CREATE OR REPLACE TABLE `${PROJECT_ID}.aimfg_shopfloor.maintenance_logs` (
  work_order_id STRING,
  logged_date DATE,
  machine_id STRING,
  line_id STRING,
  technician_role STRING,
  issue_summary STRING,
  root_cause STRING,
  action_taken STRING,
  downtime_minutes INT64,
  status STRING
);
