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

The dataset (`data/fulfillment_telemetry.csv`) contains **60 sequential daily warehouse dispatch batches** (`batch_id` 1 through 60).

Each observation records:

- `batch_id` — sequential identifier for each daily dispatch batch.
- `orders_shipped` — total number of customer orders dispatched in the batch.
- `late_orders` — number of orders that missed the carrier or warehouse SLA deadline.
- `total_fulfillment_hours` — cumulative processing and transit hours across all shipped orders.

The dataset models steady-state warehouse fulfillment interrupted by a simulated **8-day regional carrier disruption (Batches 25–32)**.

[View Fulfillment Dataset](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/blob/main/data/fulfillment_telemetry.csv)

## Methods

The pipeline applies three analytical steps.

### 1. Signal Design

Raw dispatch counts are transformed into normalized SLA indicators:

- **Late shipment rate (`late_rate`):** `late_orders` divided by `orders_shipped`.
- **Average fulfillment lead time (`avg_lead_time_hrs`):** `total_fulfillment_hours` divided by `orders_shipped`.

### 2. Anomaly Detection

Individual daily dispatch batches are flagged as anomalous when:

- `late_rate` exceeds **5.0%**, or
- `avg_lead_time_hrs` exceeds **10.0 hours**.

### 3. System Assessment

The pipeline calculates mean values across all 60 batches and classifies overall fulfillment health as:

- `STABLE` when neither mean signal exceeds its SLA threshold.
- `DEGRADED` when either mean signal exceeds its SLA threshold.

## Results

The pipeline produces the following fulfillment assessment across 60 daily dispatch batches:

| Metric | Result |
| :--- | ---: |
| Average orders shipped | 213.55 |
| Average late orders | 6.68 |
| Average late rate | 3.24% |
| Average fulfillment lead time | 8.75 hrs |
| Anomalous batches detected | 8 |
| Overall fulfillment state | **STABLE** |

![Daily Fulfillment Lead Time & Detected SLA Anomalies](assets/fulfillment_anomalies.png)

The pipeline flags **8 consecutive anomalous batches (Batches 25–32)** where late shipment
rates spiked up to **13.19%** and average lead times reached **14.50 hours**, exceeding the
configured SLA thresholds (`late_rate > 5.0%` or `avg_lead_time_hrs > 10.0 hrs`).

## Interpretation

The overall fulfillment state is **`STABLE`** because the period-wide average late rate (**3.24%**)
and average lead time (**8.75 hours**) remain below their configured SLA thresholds (`5.0%` and
`10.0 hours`). However, observation-level monitoring isolated **8 consecutive anomalous batches (Batches 25–32)**
during a simulated regional carrier disruption, confirming that period averages alone can mask multi-day
operational bottlenecks unless paired with granular anomaly logging.

## Experiment: Threshold Sensitivity (Original project before Customization)

To evaluate how sensitive the two-tier classification logic is to threshold calibration, I conducted a controlled
modification on the baseline system-metrics pipeline (`MAX_AVG_LATENCY` adjusted from `40.0 ms` to `32.0 ms`, while
keeping `MAX_ERROR_RATE` at `0.05`).

- **Hypothesis / Prediction:** Because the baseline dataset's mean latency (`33.71 ms`) exceeds the tightened `32.0 ms`
  cutoff, the overall system state should flip from `STABLE` to `DEGRADED`, and flagged individual anomalies should increase
  sharply from `7` to over `30` observations.

- **Observed Result:** As predicted, the overall classification switched to **`DEGRADED`** (`33.71 ms > 32.0 ms`), and individual
  flagged anomalies jumped from `7` to `30` **observations**.

- **Takeaway:** Setting static anomaly thresholds slightly below the normal operating baseline introduces severe alert fatigue by
  flagging routine operating variance as degraded performance.

| Configuration | Latency Threshold | Mean Latency | Flagged Anomalies | Overall State |
| :--- | :---: | :---: | :---: | :---: |
| Baseline | `40.0 ms` | `33.71 ms` | 7 | `STABLE` |
| Experiment (D2) | `32.0 ms` | `33.71 ms` | 30 | `DEGRADED` |


## Limitations

This fulfillment assessment relies on static global thresholds (`5.0%` late rate
and `10.0-hour` lead time) applied across all 60 daily dispatch batches.

It does not yet incorporate rolling-window baseline comparisons, reference-period
drift detection, or automated real-time alerting when a bottleneck begins. Additionally,
fixed global cutoffs do not adjust for predictable operational seasonality, such as
Monday volume surges following weekend order accumulation or peak holiday shipping windows.

A future iteration could combine the persisted batch-level anomaly log (`detected_anomalies.csv`)
with rolling 7-day baselines and dynamic, day-of-week-aware SLA thresholds.

## Conclusion

Continuous intelligence connects raw warehouse telemetry, normalized SLA signals, analytical rules,
and operational interpretation.

By combining aggregate health classification with observation-level anomaly persistence and visual
control charting, this pipeline demonstrates that **an overall `STABLE` fulfillment classification
does not guarantee that every dispatch batch met customer SLA expectations.**


## Documentation Index

- **Home** - this landing page
- [**Project Instructions**](project-instructions.md)
- [**Glossary**](glossary.md)
- [**API**](api.md)
- [**Reactive App**](./app/index.html)


## Project Links

- [GitHub Repository](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment)
- [Example Pipeline](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/blob/main/src/cintel/continuous_intelligence.py)
- [Results and Artifacts 1](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/tree/main/artifacts)
- [Results and Artifacts 2](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/blob/main/docs/assets/fulfillment_anomalies.png)

## Project Resources

- [Project Instructions](project-instructions.md)
- [Professional Python Guide](https://denisecase.github.io/pro-analytics-02/)
- [Professional Python Project Explainer](https://pup-pack.github.io/professional-python-project-explainer/).
- [Suggested Datasets](https://denisecase.github.io/pro-analytics-02/reference/datasets/cintel/)
