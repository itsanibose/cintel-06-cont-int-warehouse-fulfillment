"""app.py - Reactive marimo app for this project.

Marimo adds reactive controls.
Every function below is a marimo cell.

RUN LOCALLY:

  uv run marimo edit src/cintel/app.py     # edit
  uv run marimo run  src/cintel/app.py     # run as an app (CTRL+c quits)

WASM DEPENDENCIES:

Under WebAssembly (emscripten) the browser has no project environment.
This app uses polars and altair in addition to marimo, and cintel.utils_system
imports matplotlib, so the first cell installs them with micropip
when running under WASM.

NO LOGGING:

A browser-based WASM app has no persistent Python server to store log files,
so this notebook configures no logging.

PLAN CELLS FIRST

1. Imports (installs WASM deps, returns shared imports)
2. Opening title and introduction (Markdown)
3. Load warehouse fulfillment telemetry and design SLA signals
   (same cell handles local and WASM environments, via cintel.utils_system)
4. SLA threshold controls (sliders)
5. Detect SLA anomalies and assess fulfillment health (same utility
   functions as the CLI pipeline in continuous_intelligence.py)
6. Interactive SLA visualizations (Altair control chart + quadrant scatter)
7. Show the results (state label + summary + anomalous batches table)
8. Closing (Markdown)

Note: marimo triggers @app.cell functions automatically; we never call them.
The names starting with "_" are for our own organization; the engine ignores
them.
"""

# === ONLY THIS AT THE TOP OF THE FILE ===

import marimo

__generated_with = "0.25.0"

app = marimo.App(width="medium")

# === FIRST CELL IMPORTS AND RETURNS DEPENDENCIES TO MAKE IT SELF-CONTAINED ===


@app.cell
async def _():
    import sys

    if sys.platform == "emscripten":
        import micropip

        await micropip.install(["polars", "matplotlib", "altair"])

    import altair as alt
    import marimo as mo
    import polars as pl

    from cintel.utils_system import (
        assess_fulfillment_health,
        design_fulfillment_signals,
        detect_sla_anomalies,
        load_fulfillment_metrics,
    )

    return (
        alt,
        assess_fulfillment_health,
        design_fulfillment_signals,
        detect_sla_anomalies,
        load_fulfillment_metrics,
        mo,
        pl,
        sys,
    )


# === TITLE AND INTRODUCTION ===


@app.cell
def _(mo):
    mo.md(r"""
    # Continuous Intelligence: Warehouse Fulfillment & Carrier SLAs

    Brings together signal design (Module 3) and anomaly detection
    (Module 2) to assess the overall state of warehouse fulfillment:
    **STABLE** or **DEGRADED**.

    Each row is one daily dispatch batch. Two SLA signals are designed
    from the raw counts:

    - **late_rate** = late_orders / orders_shipped
    - **avg_lead_time_hrs** = total_fulfillment_hours / orders_shipped

    Move the sliders below to change what counts as an SLA breach.
    """)


# === LOAD FULFILLMENT TELEMETRY AND DESIGN SLA SIGNALS ===


@app.cell
def _(design_fulfillment_signals, load_fulfillment_metrics, mo, sys):
    """Load fulfillment telemetry and design SLA signals. Two environments, one cell.

    Locally, polars reads the CSV from data/.
    Under WASM (emscripten), Pyodide's open_url() fetches the CSV from
    public/ and load_fulfillment_metrics() reads it from there instead.
    """
    notebook_location = mo.notebook_location()

    if notebook_location is None:
        raise RuntimeError("Unable to determine notebook location.")

    filename = "fulfillment_telemetry.csv"

    if sys.platform == "emscripten":
        from pyodide.http import open_url  # ty: ignore[import-not-found]

        data_url = notebook_location / "public" / filename
        df = load_fulfillment_metrics(open_url(str(data_url)))
    else:
        data_path = notebook_location.parents[1] / "data" / filename
        df = load_fulfillment_metrics(data_path)

    df = design_fulfillment_signals(df)
    return (df,)


# === SLA THRESHOLD CONTROLS ===


@app.cell
def _(mo):
    # Defaults match LATE_RATE_THRESHOLD and LEAD_TIME_THRESHOLD_HRS
    # in continuous_intelligence.py.
    max_late_rate = mo.ui.slider(
        0.0, 0.30, value=0.05, step=0.01, label="Max late rate"
    )
    max_lead_time = mo.ui.slider(
        0.0, 24.0, value=10.0, step=0.5, label="Max avg lead time (hrs)"
    )
    mo.hstack([max_late_rate, max_lead_time])
    return max_late_rate, max_lead_time


# === DETECT SLA ANOMALIES AND ASSESS HEALTH (SAME LOGIC AS THE CLI PIPELINE) ===


@app.cell
def _(
    assess_fulfillment_health,
    detect_sla_anomalies,
    df,
    max_late_rate,
    max_lead_time,
    pl,
):
    flagged_df = detect_sla_anomalies(
        df,
        late_rate_threshold=max_late_rate.value,
        lead_time_threshold_hrs=max_lead_time.value,
    )
    anomalies_df = flagged_df.filter(pl.col("is_anomaly"))

    summary_df = assess_fulfillment_health(
        flagged_df,
        late_rate_threshold=max_late_rate.value,
        lead_time_threshold_hrs=max_lead_time.value,
    )
    return anomalies_df, flagged_df, summary_df


# === INTERACTIVE SLA VISUALIZATIONS ===


@app.cell
def _(alt, flagged_df, max_late_rate, max_lead_time, mo):
    chart_data = alt.Data(values=flagged_df.to_dicts())

    # Chart 1: Daily Lead Time Control Chart with Dynamic Threshold Rule
    lead_line = (
        alt.Chart(chart_data)
        .mark_line(color="#1f77b4", strokeWidth=2)
        .encode(
            x=alt.X("batch_id:Q", title="Dispatch Batch ID (Day)"),
            y=alt.Y("avg_lead_time_hrs:Q", title="Avg Lead Time (Hours)"),
        )
    )

    lead_anomalies = (
        alt.Chart(chart_data)
        .transform_filter(alt.datum.is_anomaly)
        .mark_circle(color="#d62728", size=75)
        .encode(
            x="batch_id:Q",
            y="avg_lead_time_hrs:Q",
            tooltip=[
                alt.Tooltip("batch_id:Q", title="Batch ID"),
                alt.Tooltip("orders_shipped:Q", title="Orders Shipped"),
                alt.Tooltip("late_rate:Q", title="Late Rate", format=".2%"),
                alt.Tooltip(
                    "avg_lead_time_hrs:Q", title="Lead Time (hrs)", format=".2f"
                ),
            ],
        )
    )

    lead_threshold_rule = (
        alt.Chart(alt.Data(values=[{"threshold": max_lead_time.value}]))
        .mark_rule(color="#d62728", strokeDash=[6, 4], strokeWidth=2)
        .encode(y="threshold:Q")
    )

    control_chart = (lead_line + lead_anomalies + lead_threshold_rule).properties(
        title="Daily Lead Time vs. SLA Threshold",
        width=410,
        height=260,
    )

    # Chart 2: Late Rate vs. Lead Time Quadrant Scatter
    quadrant_scatter = (
        alt.Chart(chart_data)
        .mark_circle(size=65, opacity=0.85)
        .encode(
            x=alt.X(
                "late_rate:Q",
                title="Late Shipment Rate",
                axis=alt.Axis(format="%"),
            ),
            y=alt.Y("avg_lead_time_hrs:Q", title="Avg Lead Time (Hours)"),
            color=alt.Color(
                "is_anomaly:N",
                scale=alt.Scale(domain=[False, True], range=["#1f77b4", "#d62728"]),
                legend=alt.Legend(title="SLA Breach"),
            ),
            tooltip=[
                alt.Tooltip("batch_id:Q", title="Batch ID"),
                alt.Tooltip("orders_shipped:Q", title="Orders Shipped"),
                alt.Tooltip("late_rate:Q", title="Late Rate", format=".2%"),
                alt.Tooltip(
                    "avg_lead_time_hrs:Q", title="Lead Time (hrs)", format=".2f"
                ),
            ],
        )
        .properties(
            title="SLA Quadrant: Late Rate vs. Lead Time",
            width=360,
            height=260,
        )
    )

    late_threshold_rule = (
        alt.Chart(alt.Data(values=[{"threshold": max_late_rate.value}]))
        .mark_rule(color="#d62728", strokeDash=[6, 4], strokeWidth=1.5)
        .encode(x="threshold:Q")
    )

    mo.hstack(
        [
            mo.ui.altair_chart(control_chart),
            mo.ui.altair_chart(quadrant_scatter + late_threshold_rule),
        ]
    )


# === SHOW THE RESULTS ===


@app.cell
def _(mo, summary_df):
    state = summary_df.to_dicts()[0]["overall_state"]
    color = "#1b8a3d" if state == "STABLE" else "#d62728"
    mo.md(
        f'## Fulfillment state: <span style="color: {color}; font-weight: bold;">{state}</span>'
    )


@app.cell
def _(mo, summary_df):
    mo.ui.table(summary_df)


@app.cell
def _(anomalies_df, mo):
    mo.md(f"**{anomalies_df.height} anomalous dispatch batches** at these thresholds.")


@app.cell
def _(anomalies_df, mo):
    mo.ui.table(anomalies_df)


# === TYPICALLY END WITH A MARKDOWN SOURCE LINK AND CLOSING ===


@app.cell
def _(mo):
    mo.md(r"""
    ---
    [😊 Learn more at marimo.io](https://marimo.io/)
    ---

    **Running locally?**
    To stop the app, click in the VS Code terminal,
    then press **CTRL** and **c** together (CTRL+c).
    When it asks "Are you sure you want to quit? (y/N)",
    type **y** and press **Enter**.
    ---
    """)


if __name__ == "__main__":
    app.run()
