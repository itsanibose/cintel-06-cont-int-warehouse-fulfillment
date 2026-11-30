# Supply Chain Warehouse Fulfillment & Carrier SLA Monitor

Continuous Intelligence | Project 06 | Custom Application

**Author:** Anindya Bose | **Date:** November 2026

## Overview & Methods

This project adapts a continuous intelligence pipeline (`src/cintel/continuous_intelligence.py` 
and `src/cintel/utils_system.py`) to monitor **Supply Chain Warehouse Fulfillment & Carrier SLAs** 
using Python and Polars. The workflow combines signal design, batch-level anomaly detection 
(`late_rate > 5.0%` or `avg_lead_time_hrs > 10.0 hrs`), system health assessment (`STABLE` vs. `DEGRADED`), 
and artifact persistence to `docs/assets/detected_anomalies.csv` and `docs/assets/fulfillment_anomalies.png`.


## Data

The example dataset contains 60 observations
of system activity.

Each observation records:

- Requests handled.
- Errors encountered.
- Total response time in milliseconds.

The dataset includes a period of elevated
errors and response times.

[View Example Dataset](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/blob/main/data/fulfillment_telemetry.csv)

## Methods

The pipeline applies three analytical steps.

### 1. Signal Design

Raw measurements are transformed into:

- Error rate: errors divided by requests.
- Average latency: total latency divided by requests.

### 2. Anomaly Detection

Individual observations are flagged when:

- Error rate exceeds 5%, or
- Average latency exceeds 40 milliseconds.

### 3. System Assessment

The pipeline calculates mean values
across all observations.

It classifies the overall system state as:

- `STABLE` when neither mean signal exceeds its threshold.
- `DEGRADED` when either mean signal exceeds its threshold.

## Results

The example produces the following assessment.

| Metric               |   Result |
| -------------------- | -------: |
| Average requests     |   157.35 |
| Average errors       |     4.43 |
| Average error rate   |    2.65% |
| Average latency      | 33.71 ms |
| Overall system state |   STABLE |

The pipeline also identifies **7 anomalous observations**
using its individual-observation thresholds.

[View System Assessment](https://github.com/denisecase/cintel-06-continuous-intelligence/blob/main/artifacts/system_assessment.csv)

## Interpretation

The overall assessment is `STABLE`
because the average error rate and latency
remain below their configured thresholds.

However, several individual observations
exceed the anomaly thresholds.

This distinction is important.

A system may appear stable when summarized
across an entire observation period
while experiencing shorter episodes
of degraded performance.

Monitoring should consider both overall
conditions and localized anomalies.

## Experiment: Threshold Sensitivity

To evaluate how sensitive the two-tier classification logic is to threshold calibration, I conducted a controlled modification on the baseline system-metrics pipeline (`MAX_AVG_LATENCY` adjusted from `40.0 ms` to `32.0 ms`, while keeping `MAX_ERROR_RATE` at `0.05`).

- **Hypothesis / Prediction:** Because the baseline dataset's mean latency (`33.71 ms`) exceeds the tightened `32.0 ms` cutoff, the overall system state should flip from `STABLE` to `DEGRADED`, and flagged individual anomalies should increase sharply from `7` to over `30` observations.
- **Observed Result:** As predicted, the overall classification switched to **`DEGRADED`** (`33.71 ms > 32.0 ms`), and individual flagged anomalies jumped from **`7` to `30` observations**.
- **Takeaway:** Setting static anomaly thresholds slightly below the normal operating baseline introduces severe alert fatigue by flagging routine operating variance as degraded performance.

| Configuration | Latency Threshold | Mean Latency | Flagged Anomalies | Overall State |
| :--- | :---: | :---: | :---: | :---: |
| Baseline | `40.0 ms` | `33.71 ms` | 7 | `STABLE` |
| Experiment (D2) | `32.0 ms` | `33.71 ms` | 38 | `DEGRADED` |

## Limitations

The example assessment is based on aggregate
means and fixed thresholds.

It does not yet incorporate rolling-window analysis,
reference-period drift comparisons,
or persistent alerting.

The final assessment artifact contains summary metrics
but does not preserve the individual anomaly records.

A more complete system could retain
observation-level evidence and combine
rolling monitoring, drift detection,
and system-state classification.

## Conclusion

Continuous intelligence connects measurements,
signals, analytical rules, and interpretation.

The example demonstrates how several techniques
can contribute to an assessment of system behavior.

Its most important finding is that
**an overall stable classification does not guarantee
that every observation was within acceptable limits.**

Effective monitoring requires both summary assessments
and sufficient detail to investigate anomalous conditions.

## Documentation Index

- **Home** - this landing page
- [**Project Instructions**](project-instructions.md)
- [**Glossary**](glossary.md)
- [**API**](api.md)
- [**Reactive App**](./app/index.html)

## Project Links

- [GitHub Repository](https://github.com/denisecase/cintel-06-continuous-intelligence)
- [Example Pipeline](https://github.com/denisecase/cintel-06-continuous-intelligence/blob/main/src/cintel/continuous_intelligence.py)
- [Results and Artifacts](https://github.com/denisecase/cintel-06-continuous-intelligence/tree/main/artifacts)

## Project Resources

- [Project Instructions](project-instructions.md)
- [Professional Python Guide](https://denisecase.github.io/pro-analytics-02/)
- [Professional Python Project Explainer](https://pup-pack.github.io/professional-python-project-explainer/).
- [Suggested Datasets](https://denisecase.github.io/pro-analytics-02/reference/datasets/cintel/)
