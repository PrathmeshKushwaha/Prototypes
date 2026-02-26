import sqlite3
import pandas as pd
from datetime import datetime

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px

# ----------------------------
# DATABASE CONFIG
# ----------------------------
DB_PATH = "data/raw_data.db"


def fetch_crypto_data():
    """
    Fetch last 24 hours of crypto data using read-only SQLite connection.
    Prevents dashboard from blocking ingestion writes.
    """

    # Read-only SQLite connection using URI
    conn = sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True
    )

    query = """
        SELECT symbol,
               price_usd,
               market_cap,
               volume_24h,
               api_last_updated,
               ingestion_timestamp
        FROM crypto_silver
        WHERE symbol IN ('BTC', 'ETH', 'SOL')
        AND ingestion_timestamp >= datetime('now', '-1 day')
        ORDER BY api_last_updated ASC
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    if not df.empty:
        df["api_last_updated"] = pd.to_datetime(df["api_last_updated"])
        df["ingestion_timestamp"] = pd.to_datetime(df["ingestion_timestamp"])

    return df



# ----------------------------
# DASH APP SETUP
# ----------------------------
app = dash.Dash(__name__)
app.title = "Crypto Live Dashboard"


app.layout = html.Div([
    html.H1("Crypto Market Dashboard"),

    # Last sync indicator
    html.Div(id="last-sync", style={"marginBottom": "20px"}),

    # ---------------- TABLE ----------------
    html.H3("Real-time Price Table"),
    dash_table.DataTable(
        id="price-table",
        columns=[
            {"name": "Symbol", "id": "symbol"},
            {"name": "Price USD", "id": "price_usd"},
            {"name": "Status", "id": "Status"},
            {"name": "Last Updated", "id": "api_last_updated"},
        ],
        style_data_conditional=[
            {
                "if": {
                    "filter_query": "{trend} > 0",
                    "column_id": "price_usd",
                },
                "backgroundColor": "#d4edda",
                "color": "#155724",
                "fontWeight": "bold",
            },
            {
                "if": {
                    "filter_query": "{trend} < 0",
                    "column_id": "price_usd",
                },
                "backgroundColor": "#f8d7da",
                "color": "#721c24",
            },
        ],
        hidden_columns=["trend", "prev_price"],
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "center"},
    ),

    html.Br(),

    # ---------------- PRICE HISTORY LINE CHART ----------------
    html.H3("Price History"),
    dcc.Graph(id="price-chart"),

    html.Br(),

    # ---------------- PRICE % CHANGE BAR CHART ----------------
    html.H3("Price % Change (Last 10 Records)"),
    dcc.Graph(id="price-change-chart"),

    # ---------------- AUTO REFRESH ----------------
    dcc.Interval(
        id="interval-component",
        interval=60 * 1000,  # 60 seconds (matches ingestion)
        n_intervals=0
    )
])


# ----------------------------
# CALLBACK FOR DATA REFRESH
# ----------------------------
@app.callback(
    [
        Output("price-table", "data"),
        Output("price-chart", "figure"),
        Output("price-change-chart", "figure"),
        Output("last-sync", "children"),
    ],
    Input("interval-component", "n_intervals")
)
def update_dashboard(n):
    df = fetch_crypto_data()

    if df.empty:
        return [], {}, {}, "No data available"

    # ----------------------------
    # Latest prices table
    # ----------------------------
    # sort properly
    df_sorted = df.sort_values(["symbol", "api_last_updated"])

    # compute previous price per coin
    df_sorted["prev_price"] = (
        df_sorted.groupby("symbol")["price_usd"].shift(1)
    )

    # determine trend
    df_sorted["trend"] = df_sorted["price_usd"] - df_sorted["prev_price"]

    # status arrows
    df_sorted["Status"] = df_sorted["trend"].apply(
        lambda x: "▲" if x > 0 else ("▼" if x < 0 else "–")
    )

    # get latest record per coin
    latest_df = df_sorted.groupby("symbol").tail(1)

    table_data = latest_df.to_dict("records")


    # ----------------------------
    # Price history chart
    # ----------------------------
    price_fig = px.line(
        df,
        x="api_last_updated",
        y="price_usd",
        color="symbol",
        title="Crypto Price Trends (USD)",
        markers=True
    )

    price_fig.update_yaxes(rangemode="normal")

    # ----------------------------
    # Price % change bar chart
    # ----------------------------
    df_sorted = df.sort_values(["symbol", "api_last_updated"])

    # compute percentage change per coin
    df_sorted["pct_change"] = (
        df_sorted.groupby("symbol")["price_usd"].pct_change() * 100
    )

    # get last 10 records across coins
    change_df = df_sorted.dropna(subset=["pct_change"]).tail(10)

    # color mapping
    change_df["color"] = change_df["pct_change"].apply(
        lambda x: "green" if x >= 0 else "red"
    )

    change_fig = px.bar(
        change_df,
        x="api_last_updated",
        y="pct_change",
        color="color",
        color_discrete_map={"green": "green", "red": "red"},
        title="Price % Change (Last 10 Records)"
    )

    change_fig.update_layout(showlegend=False)

    # ----------------------------
    # Last sync indicator
    # ----------------------------
    last_sync_time = df["ingestion_timestamp"].max()
    last_sync_text = f"Last Sync: {last_sync_time}"

    return table_data, price_fig, change_fig, last_sync_text


if __name__ == "__main__":
    app.run(debug=True)
