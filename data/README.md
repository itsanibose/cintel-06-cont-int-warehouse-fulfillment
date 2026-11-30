# Data Card: Warehouse Fulfillment Telemetry (`fulfillment_telemetry.csv`)

## Overview
- **Source:** Synthetic operational dataset generated for Project 06 (`cintel-06-cont-int-warehouse-fulfillment`).
- **Granularity:** 60 sequential daily warehouse dispatch batches (`batch_id` 1 through 60).
- **Scenario:** Models steady-state warehouse fulfillment operations interrupted by a simulated 8-day regional carrier and dock bottleneck across **Batches 25–32**.

## Schema & Derived Signals
For complete schema details, column definitions, and SLA thresholds (`late_rate <= 5.0%`, `avg_lead_time_hrs <= 10.0 hrs`), please consult the full data card in the referenced repository file `data/README.md`.
