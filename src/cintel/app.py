"""app.py - Reactive marimo app for this project."""

import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
async def _():
    import sys

    if sys.platform == "emscripten":
        import micropip

        await micropip.install(["polars", "altair"])

    import altair as alt
    import marimo as mo
    import polars as pl

    return alt, mo, pl, sys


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


@app.cell
def _(mo, pl, sys):
    notebook_location = mo.notebook_location()
    if notebook_location is None:
        raise RuntimeError("Unable to determine notebook location.")

    filename = "fulfillment_telemetry.csv"

    if sys.platform == "emscripten":
        from pyodide.http import open_url  # ty: ignore[import-not-found]

        data_url = notebook_location / "public" / filename
        df_raw = pl.read_csv(open_url(str(data_url)))
    else:
        data_path = notebook_location.parents[1] / "data" / filename
        df_raw = pl.read_csv(data_path)

    is_orders_positive = pl.col("orders_shipped") > 0
    df = df_raw.with_columns(
        [
            pl.when(is_orders_positive)
            .then(pl.col("late_orders") / pl.col("orders_shipped"))
            .otherwise(0.0)
            .alias("late_rate"),
            pl.when(is_orders_positive)
            .then(pl.col("total_fulfillment_hours") / pl.col("orders_shipped"))
            .otherwise(0.0)
            .alias("avg_lead_time_hrs"),
        ]
    )
    return (df,)


@app.cell
def _(mo):
    max_late_rate = mo.ui.slider(
        0.0, 0.30, value=0.05, step=0.01, label="Max late rate"
    )
    max_lead_time = mo.ui.slider(
        0.0, 24.0, value=10.0, step=0.5, label="Max avg lead time (hrs)"
    )
    mo.hstack([max_late_rate, max_lead_time])
    return max_late_rate, max_lead_time


@app.cell
def _(df, max_late_rate, max_lead_time, pl):
    flagged_df = df.with_columns(
        [
            (
                (pl.col("late_rate") > max_late_rate.value)
                | (pl.col("avg_lead_time_hrs") > max_lead_time.value)
            ).alias("is_anomaly")
        ]
    )
    anomalies_df = flagged_df.filter(pl.col("is_anomaly"))

    summary_df = flagged_df.select(
        [
            pl.col("orders_shipped").mean().round(2).alias("avg_orders_shipped"),
            pl.col("late_orders").mean().round(2).alias("avg_late_orders"),
            pl.col("late_rate").mean().round(4).alias("avg_late_rate"),
            pl.col("avg_lead_time_hrs").mean().round(2).alias("avg_lead_time_hrs"),
        ]
    ).with_columns(
        [
            pl.lit(anomalies_df.height).alias("anomalous_batches"),
            pl.when(
                (pl.col("avg_late_rate") > max_late_rate.value)
                | (pl.col("avg_lead_time_hrs") > max_lead_time.value)
            )
            .then(pl.lit("DEGRADED"))
            .otherwise(pl.lit("STABLE"))
            .alias("overall_state"),
        ]
    )
    return anomalies_df, flagged_df, summary_df


@app.cell
def _(alt, flagged_df, max_late_rate, max_lead_time, mo):
    chart_data = alt.Data(values=flagged_df.to_dicts())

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


@app.cell
def _(mo):
    mo.md(r"""
    ---
    [😊 Learn more at marimo.io](https://marimo.io)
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
