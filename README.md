# cintel-06-cont-int-warehouse-fulfillment

[![Python 3.14](https://img.shields.io/badge/python-3.14%2B-blue?logo=python)](pyproject.toml)
[![CI](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/actions/workflows/ci-python-zensical.yml/badge.svg)](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/actions/workflows/ci-python-zensical.yml)
[![Documentation](https://img.shields.io/badge/docs-site-blue?logo=github)](https://itsanibose.github.io/cintel-06-cont-int-warehouse-fulfillment/)

[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-2F80ED)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-purple)](https://zensical.org/)
[![MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

> Combine monitoring signals and anomaly detection to assess system health.

## Project Overview

Author: Anindya Bose

Date: 2026 November

This project adapts a continuous intelligence pipeline to monitor **Supply Chain Warehouse Fulfillment & Carrier SLAs** using Python and Polars.
Rather than relying solely on monthly or period-wide averages—which can mask acute warehouse bottlenecks—the pipeline combines aggregate SLA
classification (`STABLE` vs. `DEGRADED`) with observation-level anomaly detection and artifact persistence.

The project is configured in
[pyproject.toml](pyproject.toml).

## Data

The project uses daily warehouse dispatch batch telemetry from `data/fulfillment_telemetry.csv`.

Each observation includes:

- `batch_id` - sequential identifier for each daily dispatch batch.
- `orders_shipped` - total number of customer orders dispatched in the batch.
- `late_orders` - number of orders that missed the carrier or warehouse SLA deadline.
- `total_fulfillment_hours` - cumulative processing and transit hours across all shipped orders.

The dataset includes 60 daily batches with a simulated 8-day regional carrier disruption (Batches 25–32)
to demonstrate an integrated SLA monitoring assessment.

## Approach

The pipeline uses Polars to:

1. Read daily warehouse dispatch batch measurements.
2. Calculate normalized signals: late shipment rate (`late_rate`) and average fulfillment lead time (`avg_lead_time_hrs`).
3. Identify individual batches exceeding defined SLA thresholds (`late_rate > 5.0%` or `avg_lead_time_hrs > 10.0 hrs`).
4. Summarize overall fulfillment performance across the observation period and persist anomalous batch records to `docs/assets/detected_anomalies.csv`.
5. Assign an overall fulfillment health classification (`STABLE` vs. `DEGRADED`) and generate a visual SLA control chart (`docs/assets/fulfillment_anomalies.png`).

Explore these project components:

- [pyproject.toml](pyproject.toml) - project configuration and dependencies.
- [src/cintel/continuous_intelligence.py](src/cintel/continuous_intelligence.py) - integrated fulfillment SLA monitoring pipeline.
- [data/](data/) - daily warehouse dispatch batch measurements.
- [artifacts/](artifacts/) - generated fulfillment assessment summary.
- [tests/](tests/) - automated tests.
- [.github/workflows/](.github/workflows/) - automated checks and documentation deployment.
- [docs/](docs/) - project documentation, visual SLA control chart, and detected anomaly logs.

## Run the Project

Follow the [Professional Python Workflow Guide](https://denisecase.github.io/pro-analytics-02/)
to set up your machine and project environment.

From a VS Code terminal in the project root:

```shell
uv sync
uv run python -m cintel.continuous_intelligence
```

## Run the Reactive App

Launch the interactive `marimo` dashboard directly from a VS Code
terminal in the project root (hit `CTRL + c` to quit):

```shell
uv run marimo run src/cintel/app.py
```

The interactive app features:
- **Dynamic SLA Threshold Sliders:** Adjust `Max late rate` and `Max avg lead time (hrs)` in real time to observe sensitivity trade-offs.
- **Interactive Altair Visualizations:** Synchronized daily lead-time control chart and late-rate vs. lead-time quadrant scatter plot with live threshold rules and batch tooltips.
- **Color-Coded Health Classification:** Real-time **STABLE** (green) / **DEGRADED** (red) status indicator alongside the filtered anomalous

## Results

The pipeline summarizes the monitored fulfillment signals,
writes `artifacts/system_assessment.csv`, exports anomalous batches to `docs/assets/detected_anomalies.csv`,
and generates the SLA control chart at `docs/assets/fulfillment_anomalies.png`.

![Daily Fulfillment Lead Time & Detected SLA Anomalies](docs/assets/fulfillment_anomalies.png)

Across 60 daily batches, the warehouse achieved a **3.24% average late rate** and **8.75-hour average lead time**,
classifying overall fulfillment health as **STABLE** while isolating **8 consecutive anomalous batches (Batches 25–32)**
where late rates exceeded 13% and lead times spiked up to 14.5 hours.

The pipeline classifies the overall fulfillment state as:

- **STABLE** - summary SLA signals remain within the defined thresholds (`late_rate <= 5.0%` and `avg_lead_time_hrs <= 10.0 hrs`).
- **DEGRADED** - one or more summary SLA signals exceed the defined thresholds.

Successful execution produces a terminal message:

```shell
========================
Pipeline executed successfully!
========================
```

A `project.log` file is created in the project root.

This confirms that the Python pipeline executes
and the logging system works.

## Verification

Run the automated tests:

```shell
uv run pytest
```

## Project Documentation

The [hosted documentation site](https://itsanibose.github.io/cintel-06-cont-int-warehouse-fulfillment/)
is published using Zensical and GitHub Pages.

The documentation site is used to present the project report,
covering such sections as data, methods, results, visualizations,
interpretation, and conclusions.

## CI/CD and GitHub Actions

This project includes continuous integration and continuous deployment (CI/CD)
to check project files and publish the docs.
GitHub Actions include:

- [CI: Python and Documentation Checks](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/actions/workflows/ci-python-zensical.yml)
- [CD: Documentation Deployment](https://github.com/itsanibose/cintel-06-cont-int-warehouse-fulfillment/actions/workflows/deploy-zensical.yml)

## Developer Reference

Follow the
[Professional Python Workflow Guide](https://denisecase.github.io/pro-analytics-02/)
for **detailed instructions and troubleshooting**.

### Initialize and Update the Python Environment

With the project open in VS Code, open a VS Code terminal.
Paste each command and hit Enter or Return after to run it.

```shell
uvx pup-clean --delete
uv self update
uv python pin 3.14
uv python install
uv lock --upgrade
uv sync
uv audit
```

### Set Up and Run Git Hooks

Set up and run the git hooks to perform
basic checks automatically before
any changes get pushed to GitHub.

In the VS Code terminal,
paste each command and hit Enter or Return after to run it.

```shell
uvx prek install --force
uvx prek update --freeze --cooldown-days 7

git add -A
uvx prek run --all-files
# repeat if changes were made
uvx prek run --all-files
```

### Run Common Chores

Run linters, formatters, type checks, tests, and
build the documentation.

```shell
uv run ruff check . --fix
uv run ruff format .

uv run ty check
uv run python -m pytest
uv run python -m zensical build
```

### Git add-commit-push to GitHub

After making useful changes, save your work to GitHub.

```shell
git add -A
git commit -m "describe your changes in quotes"
git push -u origin main
```

## Developer Notes

- Use the **UP ARROW** and **DOWN ARROW** in the terminal to scroll through past commands.
- Use `CTRL+f` to find (and replace) text within a file.

## Developer Tools

This project uses professional Python tools to support development,
testing, documentation, and code quality.

- [uv](https://docs.astral.sh/uv/) - Python environments and dependencies.
- [Ruff](https://docs.astral.sh/ruff/) - Python linting and formatting, configured in [.ruff.toml](.ruff.toml).
- [ty](https://docs.astral.sh/ty/) - Python type checking.
- [pytest](https://docs.pytest.org/) - automated Python testing, configured in [.pytest.toml](.pytest.toml).
- [prek](https://prek.j178.dev/) - Git hooks and automated checks, configured in [prek.toml](prek.toml).
- [Zensical](https://zensical.org/) - project documentation, configured in [zensical.toml](zensical.toml).

## Links

- [Hosted Documentation](https://itsanibose.github.io/cintel-06-cont-int-warehouse-fulfillment/)
- [Professional Python Workflow Guide](https://denisecase.github.io/pro-analytics-02/)
- [Citation](CITATION.cff)
- [License](LICENSE)
