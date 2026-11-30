"""continuous_intelligence.py - Project script (example).

Author: Anindya Bose
Date: 2026-11-29

System Metrics Data

- Data represents recent observations from a monitored system.
- Each row represents one observation of system activity.

- The CSV file includes these columns:
  - requests: number of requests handled
  - errors: number of failed requests
  - total_latency_ms: total response time in milliseconds

Purpose

- Read system metrics from a CSV file.
- Apply multiple continuous intelligence techniques learned earlier:
  - anomaly detection
  - signal design
  - simple drift-style reasoning
- Summarize the system's current state.
- Save the resulting system assessment as a CSV artifact.
- Log the pipeline process to assist with debugging and transparency.

Questions to Consider

- What signals best summarize the health of a system?
- When multiple indicators change at once, how should we interpret the system's state?
- How can monitoring data support operational decisions?

Paths (relative to repo root)

    INPUT FILE: data/system_metrics.csv
    OUTPUT FILE: artifacts/system_assessment.csv

Terminal command to run this file from the root project folder

    uv run python -m cintel.continuous_intelligence

DESIGN:

Use this file to first learn and then apply your skills.

Reusable functions that do the work are kept in a utils file.
We import functions and pass in what they need through their parentheses.
Shared utility functions can be imported into a Python
module or a reactive marimo notebook app.

Reusable visualization functions may come from sources such as eda-vizkit.

SKILLS:

- Reading CSV files into Polars DataFrames.
- Defining and using constants for thresholds.
- Logging for debugging and transparency.
- Designing signals based on domain-specific rules.
- Detecting anomalies in system metrics.
"""

# === DECLARE IMPORTS ===

import logging
from pathlib import Path
from typing import Final

from datafun_toolkit.logger import get_logger, log_header, log_path
import polars as pl

from cintel.utils_system import (
    assess_fulfillment_health,
    design_fulfillment_signals,
    detect_sla_anomalies,
    load_fulfillment_metrics,
    save_sla_chart,
)

# === CONFIGURE LOGGER ===

LOG: logging.Logger = get_logger("P6", level="INFO")

# === DEFINE GLOBAL PATHS ===


ROOT_DIR: Final[Path] = Path.cwd()
DATA_DIR: Final[Path] = ROOT_DIR / "data"
ARTIFACTS_DIR: Final[Path] = ROOT_DIR / "artifacts"
DOCS_ASSETS_DIR = ROOT_DIR / "docs" / "assets"

DATA_FILE: Final[Path] = DATA_DIR / "fulfillment_telemetry.csv"
ASSESSMENT_FILE: Final[Path] = ARTIFACTS_DIR / "system_assessment.csv"
ANOMALIES_FILE = DOCS_ASSETS_DIR / "detected_anomalies.csv"
CHART_FILE = DOCS_ASSETS_DIR / "fulfillment_anomalies.png"


# === DEFINE THRESHOLDS ===

# Analysts need to know their data and
# choose thresholds that make sense for their specific use case.

LATE_RATE_THRESHOLD = 0.05  # 5.0% SLA ceiling
LEAD_TIME_THRESHOLD_HRS = 10.0  # 10.0-hour SLA ceiling

# === DEFINE THE MAIN FUNCTION ===

# === DEFINE THE MAIN FUNCTION ===


def main() -> None:
    """Run the pipeline.

    log_header() logs a standard run header.
    log_path() logs repo-relative paths (privacy-safe).
    """
    log_header(LOG, "CINTEL")

    LOG.info("========================")
    LOG.info("START main()")
    LOG.info("========================")

    log_path(LOG, "ROOT_DIR", ROOT_DIR)
    log_path(LOG, "DATA_FILE", DATA_FILE)
    log_path(LOG, "ASSESSMENT_FILE", ASSESSMENT_FILE)

    # Ensure artifacts and docs/assets directories exist
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    log_path(LOG, "ARTIFACTS_DIR", ARTIFACTS_DIR)
    log_path(LOG, "DOCS_ASSETS_DIR", DOCS_ASSETS_DIR)

    # ----------------------------------------------------
    # STEP 1: READ WAREHOUSE FULFILLMENT METRICS
    # ----------------------------------------------------
    # load_fulfillment_metrics() wraps polars' read_csv() — see utils_system.py.
    df: pl.DataFrame = load_fulfillment_metrics(DATA_FILE)

    LOG.info(f"STEP 1. Loaded {df.height} daily warehouse dispatch records")

    # ----------------------------------------------------
    # STEP 2: DESIGN SIGNALS
    # ----------------------------------------------------
    # This step connects to Module 3: Signal Design.
    # design_fulfillment_signals() adds late_rate and avg_lead_time_hrs —
    # see utils_system.py for how each normalized SLA signal is built.

    LOG.info("STEP 2. Designing fulfillment SLA signals from raw batch metrics...")

    df = design_fulfillment_signals(df)

    # ----------------------------------------------------
    # STEP 3: DETECT ANOMALIES
    # ----------------------------------------------------
    # This step connects to Module 2: Anomaly Detection.
    # Check whether batch signals exceed defined SLA thresholds.

    LOG.info("STEP 3. Checking for SLA anomalies in warehouse dispatch batches...")

    df = detect_sla_anomalies(
        df,
        late_rate_threshold=LATE_RATE_THRESHOLD,
        lead_time_threshold_hrs=LEAD_TIME_THRESHOLD_HRS,
    )
    anomalies_df = df.filter(pl.col("is_anomaly"))

    LOG.info(
        f"STEP 3. Using thresholds: LATE_RATE_THRESHOLD={LATE_RATE_THRESHOLD}, "
        f"LEAD_TIME_THRESHOLD_HRS={LEAD_TIME_THRESHOLD_HRS}"
    )
    LOG.info(f"STEP 3. Anomalous batches detected: {anomalies_df.height}")

    # ----------------------------------------------------
    # STEP 4: SUMMARIZE CURRENT FULFILLMENT HEALTH
    # ----------------------------------------------------
    # This step brings together ideas from earlier modules:
    # - Module 3: Signal Design
    # - Module 2: Anomaly Detection
    # It then adds the main goal of Module 6:
    # assess the overall fulfillment state (STABLE vs. DEGRADED).

    LOG.info("STEP 4. Summarizing fulfillment state from monitored SLA signals...")

    summary_df = assess_fulfillment_health(
        df,
        late_rate_threshold=LATE_RATE_THRESHOLD,
        lead_time_threshold_hrs=LEAD_TIME_THRESHOLD_HRS,
    )

    LOG.info("STEP 4. Fulfillment SLA assessment completed")

    # ----------------------------------------------------
    # STEP 5: SAVE ASSESSMENT, ANOMALY LOG, AND VISUAL CHART
    # ----------------------------------------------------
    summary_df.write_csv(ASSESSMENT_FILE)
    anomalies_df.write_csv(ANOMALIES_FILE)
    save_sla_chart(
        df,
        CHART_FILE,
        lead_time_threshold_hrs=LEAD_TIME_THRESHOLD_HRS,
    )

    LOG.info(f"STEP 5. Wrote system assessment file: {ASSESSMENT_FILE}")
    LOG.info(f"STEP 5. Wrote detected anomalies log: {ANOMALIES_FILE}")
    LOG.info(f"STEP 5. Wrote SLA control chart: {CHART_FILE}")

    LOG.info("========================")
    LOG.info("Pipeline executed successfully!")
    LOG.info("========================")
    LOG.info("END main()")


# === CONDITIONAL EXECUTION GUARD ===

if __name__ == "__main__":
    main()
