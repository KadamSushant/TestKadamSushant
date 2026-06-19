"""
Main Streamlit Application - Portfolio Management Dashboard

This is the entry point for the Streamlit application.
Run with: streamlit run app/main.py
"""

import logging
import os
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Ensure the workspace root is on sys.path so `app` imports work from any run location
APP_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

from app.utils.date_utils import fiscal_year_end_dt, fiscal_year_label  # noqa: E402

# Import file loading utilities
from app.utils.file_loader import clean_portfolio, load_all_data  # noqa: E402
from app.utils.formatters import format_labels  # noqa: E402
from app.utils.streamlit_helpers import (  # noqa: E402
    initialize_session_state,
    show_error_message,
    show_success_message,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure the page
st.set_page_config(
    page_title="Portfolio Management Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Add custom styling
st.markdown(
    """
    <style>
    .main {
        padding: 0rem 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_portfolio_data():
    """
    Load all portfolio data files from data/raw folder.
    Uses Streamlit cache for performance.

    Returns:
        tuple: (dividend_df, sector_df, nifty_df) or (None, None, None) on error
    """
    try:
        logger.info("Loading portfolio data files from data/raw/...")

        # Load all data files
        dividend_df, sector_df, nifty_df = load_all_data(
            dividend_file="Corporate-Action.csv",
            sector_file="clean_z_trans_sector.csv",
            nifty_file="nifty.csv",
            base_path="data/raw",
        )

        logger.info("✓ All data files loaded successfully")
        return dividend_df, sector_df, nifty_df

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        return None, None, None
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        return None, None, None


def initialize_app_data():
    """
    Initialize application session state with loaded data.
    Called on app startup.
    """
    defaults = {
        "dividends_df": None,
        "sector_df": None,
        "nifty_df": None,
        "transactions_df": None,
        "data_loaded": False,
        "selected_symbol": None,
        "selected_sector": None,
        "analysis_type": "Overview",
    }
    initialize_session_state(defaults)


def add(a, b):
    x = a + b
    return x


def main():
    """Main application function."""

    # Initialize app data on first run
    initialize_app_data()

    # Load portfolio data if not already loaded
    if not st.session_state.data_loaded:
        with st.spinner("Loading portfolio data..."):
            div_df, sect_df, nifty_df = load_portfolio_data()

            if div_df is not None and sect_df is not None and nifty_df is not None:
                st.session_state.dividends_df = div_df
                st.session_state.sector_df = sect_df
                st.session_state.nifty_df = nifty_df
                st.session_state.data_loaded = True
                logger.info("Data loaded into session state")
            else:
                st.warning(
                    "⚠️ Could not load some data files. "
                    "Please check if files exist in data/raw/"
                )

    # Header
    st.title("🚀 Portfolio Management Dashboard")
    st.markdown("---")

    # Display data status
    with st.sidebar:
        st.subheader("📊 Data Status")
        col1, col2 = st.columns(2)
        with col1:
            if st.session_state.data_loaded:
                st.success("✓ Data Loaded")
            else:
                st.error("✗ Data Missing")
        with col2:
            if st.button("🔄 Reload Data"):
                st.cache_data.clear()
                st.rerun()

    # Sidebar navigation
    st.sidebar.header("Navigation")
    page = st.sidebar.radio("Select a page:", ["Home", "Data Analysis", "About"])

    # Page routing
    if page == "Home":
        show_home()
    elif page == "Data Analysis":
        show_data_analysis()
    elif page == "About":
        show_about()


def show_home():
    """Display the home page."""
    st.header("Welcome to Portfolio Management Dashboard!")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📤 User Upload Feature")
        uploaded_file = st.file_uploader(
            "Upload Transaction File (CSV)",
            type=["csv"],
            help=(
                "Upload your transaction CSV file with columns: "
                "Trade Date, Symbol, Trade Type, Quantity, Price, ISIN"
            ),
        )
        if uploaded_file is not None:
            try:
                transactions_df = pd.read_csv(uploaded_file)
                cleaned_df = clean_portfolio(transactions_df)
                st.session_state.transactions_df = cleaned_df
                show_success_message(
                    f"✓ Cleaned and loaded {len(cleaned_df)} transactions"
                )
            except ValueError as e:
                show_error_message(e, "Column Validation Error")
            except Exception as e:
                show_error_message(e, "File Processing Error")

    with col2:
        st.subheader("🎯 Loaded Data")
        if st.session_state.data_loaded:
            metric1, metric2, metric3 = st.columns(3)

            with metric1:
                div_count = (
                    len(st.session_state.dividends_df)
                    if st.session_state.dividends_df is not None
                    else 0
                )
                st.metric(label="Dividends", value=f"{div_count:,}")

            with metric2:
                sect_count = (
                    len(st.session_state.sector_df)
                    if st.session_state.sector_df is not None
                    else 0
                )
                st.metric(label="Companies", value=f"{sect_count:,}")

            with metric3:
                trans_count = (
                    len(st.session_state.transactions_df)
                    if hasattr(st.session_state, "transactions_df")
                    and st.session_state.transactions_df is not None
                    else 0
                )
                st.metric(label="Transactions", value=f"{trans_count:,}")
        else:
            st.warning("📂 Data files not loaded. Go to Data Analysis page to load.")

    if st.session_state.data_loaded:
        st.subheader("📊 Data Overview")

        tab_list = ["Dividends", "Sectors", "NIFTY"]
        if (
            hasattr(st.session_state, "transactions_df")
            and st.session_state.transactions_df is not None
        ):
            tab_list.append("Transactions")

        tabs = st.tabs(tab_list)

        with tabs[0]:
            st.write("**Dividend Data Sample (First 5 rows)**")
            if (
                st.session_state.dividends_df is not None
                and len(st.session_state.dividends_df) > 0
            ):
                st.dataframe(
                    st.session_state.dividends_df.head(), use_container_width=True
                )
            else:
                st.info("No dividend data available")

        with tabs[1]:
            st.write("**Sector Data Sample (First 5 rows)**")
            if (
                st.session_state.sector_df is not None
                and len(st.session_state.sector_df) > 0
            ):
                st.dataframe(
                    st.session_state.sector_df.head(), use_container_width=True
                )
            else:
                st.info("No sector data available")

        with tabs[2]:
            st.write("**NIFTY Data Sample (First 5 rows)**")
            if (
                st.session_state.nifty_df is not None
                and len(st.session_state.nifty_df) > 0
            ):
                st.dataframe(st.session_state.nifty_df.head(), use_container_width=True)
            else:
                st.info("No NIFTY data available")

        if len(tab_list) > 3:
            with tabs[3]:
                st.write("**Transaction Data Sample (First 5 rows)**")
                if (
                    hasattr(st.session_state, "transactions_df")
                    and st.session_state.transactions_df is not None
                    and len(st.session_state.transactions_df) > 0
                ):
                    st.dataframe(
                        st.session_state.transactions_df.head(),
                        use_container_width=True,
                    )
                else:
                    st.info("No transaction data uploaded")


def _plot_behaviour_scatter(tranval: pd.DataFrame) -> None:
    """Render a scatter chart classifying each trade-day by 52-week zone behaviour."""
    # behaviour_config = {
    #     "Buy near 52W High":  {"color": "green",     "symbol": "triangle-up"},
    #     "Buy near 52W Low":   {"color": "darkgreen",  "symbol": "circle"},
    #     "Sell near 52W High": {"color": "orange",     "symbol": "triangle-down"},
    #     "Sell near 52W Low":  {"color": "red",        "symbol": "x"},
    #     "Neutral":            {"color": "lightgray",  "symbol": "circle-open"},
    # }

    behaviour_config = {
        "Buy near 52W High": {"color": "red", "symbol": "triangle-up"},
        "Buy near 52W Low": {"color": "darkgreen", "symbol": "circle"},
        "Sell near 52W High": {"color": "orange", "symbol": "triangle-down"},
        "Sell near 52W Low": {"color": "red", "symbol": "x"},
        # "Neutral":            {"color": "lightgray",  "symbol": "circle-open"},
    }
    fig = go.Figure()
    for behaviour, cfg in behaviour_config.items():
        subset = tranval[tranval["Behaviour"] == behaviour]
        if subset.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=subset["TradeDate"],
                y=subset["net"],
                mode="markers",
                name=behaviour,
                marker=dict(
                    color=cfg["color"],
                    symbol=cfg["symbol"],
                    size=10,
                    line=dict(width=1),
                ),
            )
        )
    fig.update_layout(
        title="Behaviour Classification: Net Buy/Sell by 52-Week Zone",
        xaxis_title="Trade Date",
        yaxis_title="Net Buy/Sell Value (₹)",
        legend_title="Behaviour",
        height=480,
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)


def buy_sell_52week_trend(
    portdf: pd.DataFrame, nifty_df: pd.DataFrame, threshold_pct: float
) -> None:
    """
    Classify each trade day by 52-week proximity zone and render charts.

    Args:
        portdf (pd.DataFrame): Portfolio transactions —
            Trade Date, Trade Type, Quantity, Price
        nifty_df (pd.DataFrame): NIFTY data — Date, Close, 52wkH, 52wkL
        threshold_pct (float): Proximity band as decimal
            (e.g. 0.05 = within 5% of 52W high/low)
    """
    df = portdf.copy()
    df = df.rename(columns={"Trade Date": "TradeDate", "Trade Type": "TradeType"})
    df["TradeDate"] = pd.to_datetime(df["TradeDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce").fillna(0.0)
    df["TradeValue"] = df["Quantity"] * df["Price"]

    buy_vals = (
        df[df["TradeType"] == "buy"]
        .groupby("TradeDate")["TradeValue"]
        .sum()
        .rename("Buy Value")
    )
    sell_vals = (
        df[df["TradeType"] == "sell"]
        .groupby("TradeDate")["TradeValue"]
        .sum()
        .rename("Sell Value")
    )
    tranval = pd.concat([buy_vals, sell_vals], axis=1).fillna(0).reset_index()
    tranval["net"] = tranval["Buy Value"] - tranval["Sell Value"]

    nifty = nifty_df[["Date", "Close", "52wkH", "52wkL"]].copy()
    nifty["Date"] = pd.to_datetime(nifty["Date"], errors="coerce")
    tranval = tranval.merge(
        nifty, left_on="TradeDate", right_on="Date", how="left"
    ).drop(columns=["Date"])

    near_high = tranval["Close"] >= tranval["52wkH"] * (1 - threshold_pct)
    near_low = tranval["Close"] <= tranval["52wkL"] * (1 + threshold_pct)

    tranval["Buy_Near_52W_High"] = (tranval["net"] > 0) & near_high
    tranval["Buy_Near_52W_Low"] = (tranval["net"] > 0) & near_low
    tranval["Sell_Near_52W_High"] = (tranval["net"] < 0) & near_high
    tranval["Sell_Near_52W_Low"] = (tranval["net"] < 0) & near_low

    def _classify(row: pd.Series) -> str:
        if row["Buy_Near_52W_High"]:
            return "Buy near 52W High"
        if row["Buy_Near_52W_Low"]:
            return "Buy near 52W Low"
        if row["Sell_Near_52W_High"]:
            return "Sell near 52W High"
        if row["Sell_Near_52W_Low"]:
            return "Sell near 52W Low"
        return "Neutral"

    tranval["Behaviour"] = tranval.apply(_classify, axis=1)

    # Chart 1: Buy/Sell bars + NIFTY close line (dual-axis)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=tranval["TradeDate"],
            y=tranval["Buy Value"],
            name="Buy Value",
            marker_color="green",
            opacity=0.75,
        )
    )
    fig.add_trace(
        go.Bar(
            x=tranval["TradeDate"],
            y=-tranval["Sell Value"],
            name="Sell Value (neg)",
            marker_color="red",
            opacity=0.75,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=tranval["TradeDate"],
            y=tranval["Close"],
            name="NIFTY Close",
            mode="lines",
            line=dict(color="steelblue", width=2),
            yaxis="y2",
        )
    )
    fig.update_layout(
        title="Buying / Selling Trend vs 52-Week High & Low",
        xaxis_title="Date",
        yaxis=dict(title="Trade Value (₹)"),
        yaxis2=dict(title="NIFTY Close", overlaying="y", side="right"),
        barmode="overlay",
        height=500,
        hovermode="x unified",
        legend=dict(orientation="h", y=-0.2),
    )
    st.plotly_chart(fig, use_container_width=True)

    # st.subheader("Daily Trade Summary")
    # st.dataframe(tranval, use_container_width=True)

    st.subheader("Behaviour Scatter")
    _plot_behaviour_scatter(tranval)


def rendersunb(merged_df: pd.DataFrame) -> None:
    """Render sunburst chart: Year → Month → Industry → Symbol sized by Trade_Value."""
    import plotly.express as px

    fig = px.sunburst(
        merged_df,
        path=["Trade_Year", "Trade_Month", "Industry", "Symbol"],
        values="Trade_Value",
        title="Portfolio Trade Value — Year → Month → Industry → Symbol",
    )
    fig.update_layout(width=1200, height=900)
    st.plotly_chart(fig, use_container_width=True)


def renederchart(
    monthly_trend: pd.DataFrame,
    industry_summary: pd.DataFrame,
    trend_type: str,
    unique_years: int,
    monthly_summary: pd.DataFrame,
) -> None:
    """Render horizontal grouped bar chart based on trend_type selection."""
    BAR_H = 45

    if trend_type == "Financial Year":
        fy_df = (
            monthly_trend.groupby("FY")[["Buy Value", "Sell Value"]]
            .sum()
            .reset_index()
            .sort_values("FY")
        )
        height = max(300, len(fy_df) * BAR_H * 2 + 100)
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                y=fy_df["FY"],
                x=fy_df["Buy Value"],
                name="Buy",
                orientation="h",
                marker_color="royalblue",
                text=format_labels(fy_df["Buy Value"]),
                textposition="outside",
            )
        )
        fig.add_trace(
            go.Bar(
                y=fy_df["FY"],
                x=fy_df["Sell Value"],
                name="Sell",
                orientation="h",
                marker_color="crimson",
                text=format_labels(fy_df["Sell Value"]),
                textposition="outside",
            )
        )
        fig.update_layout(
            title="Buy vs Sell by Financial Year",
            barmode="group",
            height=height,
            xaxis_title="Trade Value (₹)",
            yaxis_title="Financial Year",
        )
        st.plotly_chart(fig, use_container_width=True)

    elif trend_type == "Monthly":
        height = max(400, len(monthly_trend) * BAR_H * 2 + 100)
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                y=monthly_trend["Month_Label"],
                x=monthly_trend["Buy Value"],
                name="Buy",
                orientation="h",
                marker_color="royalblue",
                text=format_labels(monthly_trend["Buy Value"]),
                textposition="outside",
            )
        )
        fig.add_trace(
            go.Bar(
                y=monthly_trend["Month_Label"],
                x=monthly_trend["Sell Value"],
                name="Sell",
                orientation="h",
                marker_color="crimson",
                text=format_labels(monthly_trend["Sell Value"]),
                textposition="outside",
            )
        )
        fig.update_layout(
            title="Buy vs Sell by Month",
            barmode="group",
            height=height,
            xaxis_title="Trade Value (₹)",
            yaxis_title="Month",
        )
        st.plotly_chart(fig, use_container_width=True)

    elif trend_type == "Industry Wise":
        height = max(300, len(industry_summary) * BAR_H * 2 + 100)
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                y=industry_summary["Industry"],
                x=industry_summary["Buy Value"],
                name="Buy",
                orientation="h",
                marker_color="royalblue",
                text=format_labels(industry_summary["Buy Value"]),
                textposition="outside",
            )
        )
        fig.add_trace(
            go.Bar(
                y=industry_summary["Industry"],
                x=industry_summary["Sell Value"],
                name="Sell",
                orientation="h",
                marker_color="crimson",
                text=format_labels(industry_summary["Sell Value"]),
                textposition="outside",
            )
        )
        fig.update_layout(
            title="Buy vs Sell by Industry",
            barmode="group",
            height=height,
            xaxis_title="Trade Value (₹)",
            yaxis_title="Industry",
        )
        st.plotly_chart(fig, use_container_width=True)

    elif trend_type == "FY With Industry":
        unique_fys = (
            sorted(monthly_summary["FY"].unique())
            if "FY" in monthly_summary.columns
            else []
        )
        for fy in unique_fys:
            fy_data = (
                monthly_summary[monthly_summary["FY"] == fy]
                .groupby("Industry")[["Buy Value", "Sell Value"]]
                .sum()
                .reset_index()
                .sort_values("Buy Value", ascending=False)
            )
            height = max(300, len(fy_data) * BAR_H * 2 + 100)
            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    y=fy_data["Industry"],
                    x=fy_data["Buy Value"],
                    name="Buy",
                    orientation="h",
                    marker_color="royalblue",
                    text=format_labels(fy_data["Buy Value"]),
                    textposition="outside",
                )
            )
            fig.add_trace(
                go.Bar(
                    y=fy_data["Industry"],
                    x=fy_data["Sell Value"],
                    name="Sell",
                    orientation="h",
                    marker_color="crimson",
                    text=format_labels(fy_data["Sell Value"]),
                    textposition="outside",
                )
            )
            fig.update_layout(
                title=f"Buy vs Sell by Industry — {fy}",
                barmode="group",
                height=height,
                xaxis_title="Trade Value (₹)",
                yaxis_title="Industry",
            )
            st.plotly_chart(fig, use_container_width=True)


def mapgraph(merged_df: pd.DataFrame) -> None:
    """
    Entry-point chart orchestrator for portfolio trade data.

    Args:
        merged_df (pd.DataFrame): Portfolio transactions with TradeDate, TradeType,
            Quantity, Price, Symbol, Industry columns.
    """
    df = merged_df.copy()
    df["TradeDate"] = pd.to_datetime(df["TradeDate"], errors="coerce")
    df = df.dropna(subset=["TradeDate"])

    df["Trade_Value"] = (df["Quantity"] * df["Price"]).round(2)
    df["Trade_Year"] = df["TradeDate"].dt.year.astype(str)
    df["Trade_Month"] = df["TradeDate"].dt.strftime("%B")
    df["Month_Group"] = df["TradeDate"].dt.strftime("%B %Y")
    df["Month_Year"] = df["TradeDate"].dt.to_period("M").dt.to_timestamp()
    df["FY"] = df["TradeDate"].apply(fiscal_year_label)

    buy_df = df[df["TradeType"] == "buy"]
    sell_df = df[df["TradeType"] == "sell"]

    monthly_buy = (
        buy_df.groupby(["Month_Group", "Month_Year"])["Trade_Value"]
        .sum()
        .reset_index()
        .rename(columns={"Trade_Value": "Buy Value"})
    )
    monthly_sell = (
        sell_df.groupby(["Month_Group", "Month_Year"])["Trade_Value"]
        .sum()
        .reset_index()
        .rename(columns={"Trade_Value": "Sell Value"})
    )
    monthly_trend = (
        monthly_buy.merge(monthly_sell, on=["Month_Group", "Month_Year"], how="outer")
        .fillna(0)
        .sort_values("Month_Year")
        .reset_index(drop=True)
    )
    monthly_trend["Month_Label"] = monthly_trend["Month_Year"].dt.strftime("%b %Y")
    monthly_trend["FY"] = monthly_trend["Month_Year"].apply(fiscal_year_label)

    industry_buy = (
        buy_df.groupby("Industry")["Trade_Value"]
        .sum()
        .reset_index()
        .rename(columns={"Trade_Value": "Buy Value"})
    )
    industry_sell = (
        sell_df.groupby("Industry")["Trade_Value"]
        .sum()
        .reset_index()
        .rename(columns={"Trade_Value": "Sell Value"})
    )
    industry_summary = industry_buy.merge(
        industry_sell, on="Industry", how="outer"
    ).fillna(0)

    pivot = (
        df.groupby(["Month_Year", "Month_Group", "FY", "Industry", "TradeType"])[
            "Trade_Value"
        ]
        .sum()
        .reset_index()
        .pivot_table(
            index=["Month_Year", "Month_Group", "FY", "Industry"],
            columns="TradeType",
            values="Trade_Value",
            fill_value=0,
        )
        .reset_index()
    )
    pivot.columns.name = None
    if "buy" in pivot.columns:
        pivot = pivot.rename(columns={"buy": "Buy Value"})
    if "sell" in pivot.columns:
        pivot = pivot.rename(columns={"sell": "Sell Value"})
    for col in ("Buy Value", "Sell Value"):
        if col not in pivot.columns:
            pivot[col] = 0
    monthly_summary = pivot

    unique_years = df["Trade_Year"].nunique()

    trend_type = st.radio(
        "Select Trend View",
        ["Financial Year", "Monthly", "Industry Wise", "FY With Industry"],
        horizontal=True,
    )
    renederchart(
        monthly_trend, industry_summary, trend_type, unique_years, monthly_summary
    )

    st.subheader("Portfolio Hierarchy — Year → Month → Industry → Symbol")
    rendersunb(df)


def calporttran(cpfdf: pd.DataFrame, cdiv_filtered: pd.DataFrame) -> None:
    """
    Calculate dividend income per FY and display current/previous FY and total summary.

    Args:
        cpfdf (pd.DataFrame): Portfolio transactions with TradeDate, TradeType,
            Symbol, Quantity columns.
        cdiv_filtered (pd.DataFrame): Dividend events filtered to holding period,
            with Symbol, EventDate, Dividend columns.
    """
    if cdiv_filtered.empty:
        st.info("No dividend events match your portfolio holdings.")
        return

    # Step 1 & 2: Signed quantities and cumulative holdings per symbol
    df = cpfdf.copy()
    df["SignedQty"] = df.apply(
        lambda r: r["Quantity"] if r["TradeType"] == "buy" else -r["Quantity"], axis=1
    )
    df = df.sort_values(["Symbol", "TradeDate"])
    df["CumQty"] = df.groupby("Symbol")["SignedQty"].cumsum()
    holdings = df[["Symbol", "TradeDate", "CumQty"]].sort_values("TradeDate")

    # Step 3: merge_asof to find holdings at each dividend date
    divs = (
        cdiv_filtered[["Symbol", "EventDate", "Dividend"]]
        .dropna(subset=["Dividend"])
        .sort_values("EventDate")
    )

    results = []
    for symbol, group_divs in divs.groupby("Symbol"):
        sym_holdings = holdings[holdings["Symbol"] == symbol].sort_values("TradeDate")
        if sym_holdings.empty:
            continue
        merged = pd.merge_asof(
            group_divs.sort_values("EventDate"),
            sym_holdings[["TradeDate", "CumQty"]],
            left_on="EventDate",
            right_on="TradeDate",
            direction="backward",
        )
        merged["Symbol"] = symbol
        merged["Dividend_Amount"] = merged["CumQty"].fillna(0) * merged["Dividend"]
        results.append(merged)

    if not results:
        st.info(
            "No dividend income could be computed — "
            "no trade dates overlap dividend dates."
        )
        return

    result_df = pd.concat(results, ignore_index=True)
    result_df = result_df[result_df["CumQty"].fillna(0) > 0]

    # Step 4 & 5: FY label and aggregate
    result_df["FY"] = result_df["EventDate"].apply(fiscal_year_label)
    fy_summary = (
        result_df.groupby(["FY", "Symbol"])
        .agg(Dividend_Income=("Dividend_Amount", "sum"))
        .reset_index()
    )

    # Step 6: Holdings at FY-end (March 31 of each FY)
    fy_end_rows = []
    for fy in fy_summary["FY"].unique():
        fy_end = fiscal_year_end_dt(fy)
        for symbol in fy_summary[fy_summary["FY"] == fy]["Symbol"].unique():
            sym_h = holdings[
                (holdings["Symbol"] == symbol) & (holdings["TradeDate"] <= fy_end)
            ]
            fy_end_rows.append(
                {
                    "FY": fy,
                    "Symbol": symbol,
                    "Holdings_at_FY_End": int(sym_h.iloc[-1]["CumQty"])
                    if not sym_h.empty
                    else 0,
                }
            )

    fy_holdings_df = (
        pd.DataFrame(fy_end_rows)
        if fy_end_rows
        else pd.DataFrame(columns=["FY", "Symbol", "Holdings_at_FY_End"])
    )
    fy_full = fy_summary.merge(fy_holdings_df, on=["FY", "Symbol"], how="left")
    fy_full["Holdings_at_FY_End"] = fy_full["Holdings_at_FY_End"].fillna(0).astype(int)
    fy_full["Dividend_Income"] = fy_full["Dividend_Income"].round(2)

    # Step 7: Split into current vs previous FY
    current_fy = fiscal_year_label(pd.Timestamp.today())
    prev_fy = fiscal_year_label(pd.Timestamp.today() - pd.DateOffset(years=1))
    current_df = fy_full[fy_full["FY"] == current_fy].sort_values(
        "Dividend_Income", ascending=False
    )
    prev_df = fy_full[fy_full["FY"] == prev_fy].sort_values(
        "Dividend_Income", ascending=False
    )
    total_df = (
        fy_full.groupby("Symbol")
        .agg(Total_Dividend_Income=("Dividend_Income", "sum"))
        .reset_index()
        .sort_values("Total_Dividend_Income", ascending=False)
    )

    # Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Dividend Income", f"₹{fy_full['Dividend_Income'].sum():,.0f}")
    with col2:
        st.metric(
            f"{current_fy} Income", f"₹{current_df['Dividend_Income'].sum():,.0f}"
        )
    with col3:
        st.metric(f"{prev_fy} Income", f"₹{prev_df['Dividend_Income'].sum():,.0f}")

    # FY bar chart
    fy_totals = (
        fy_full.groupby("FY")["Dividend_Income"].sum().reset_index().sort_values("FY")
    )
    fig = go.Figure(
        go.Bar(
            x=fy_totals["FY"],
            y=fy_totals["Dividend_Income"],
            text=[f"₹{v:,.0f}" for v in fy_totals["Dividend_Income"]],
            textposition="outside",
            marker_color="steelblue",
        )
    )
    fig.update_layout(
        title="Total Dividend Income per Financial Year",
        xaxis_title="Financial Year",
        yaxis_title="Dividend Income (₹)",
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader(f"📅 Current FY — {current_fy}")
    if current_df.empty:
        st.info("No dividend income recorded for the current financial year.")
    else:
        st.dataframe(current_df.reset_index(drop=True), use_container_width=True)

    st.subheader(f"📅 Previous FY — {prev_fy}")
    if prev_df.empty:
        st.info("No dividend income recorded for the previous financial year.")
    else:
        st.dataframe(prev_df.reset_index(drop=True), use_container_width=True)

    st.subheader("📊 Total Dividend Summary (All FYs)")
    st.dataframe(total_df.reset_index(drop=True), use_container_width=True)


def show_data_analysis():
    """Display the data analysis page with loaded portfolio data."""
    st.header("📈 Data Analysis - Portfolio Data")

    if not st.session_state.data_loaded:
        st.error("❌ Data not loaded. Please check data/raw/ folder for:")
        st.write(
            """
        - Dividend-data.csv
        - clean_z_trans_sector.csv
        - nifty.csv
        """
        )
        return

    has_transactions = (
        hasattr(st.session_state, "transactions_df")
        and st.session_state.transactions_df is not None
        and len(st.session_state.transactions_df) > 0
    )

    tab_labels = ["Dividend Data", "Sector Data", "NIFTY Data"]
    if has_transactions:
        tab_labels.extend(
            ["Portfolio Analysis", "Portfolio Transaction", "Portfolio Data Analysis"]
        )

    tabs = st.tabs(tab_labels)
    tab1, tab2, tab3 = tabs[0], tabs[1], tabs[2]

    # Tab 1: Dividend Data Analysis
    with tab1:
        st.subheader("💰 Dividend Data Analysis")

        if (
            st.session_state.dividends_df is not None
            and len(st.session_state.dividends_df) > 0
        ):
            div_df = st.session_state.dividends_df

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Records", len(div_df))
            with col2:
                unique_symbols = (
                    div_df["SYMBOL"].nunique() if "SYMBOL" in div_df.columns else 0
                )
                st.metric("Unique Symbols", unique_symbols)
            with col3:
                if "Dividend" in div_df.columns:
                    avg_dividend = div_df["Dividend"].mean()
                    st.metric("Avg Dividend", f"₹ {avg_dividend:.2f}")

            st.subheader("Full Dividend Data")
            st.dataframe(div_df, use_container_width=True)

            # Statistics
            st.subheader("📊 Dividend Statistics")
            st.dataframe(div_df.describe(), use_container_width=True)
        else:
            st.warning("No dividend data available")

    # Tab 2: Sector Data Analysis
    with tab2:
        st.subheader("🏭 Sector Data Analysis")

        if (
            st.session_state.sector_df is not None
            and len(st.session_state.sector_df) > 0
        ):
            sect_df = st.session_state.sector_df

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Companies", len(sect_df))
            with col2:
                unique_sectors = (
                    sect_df["Sector"].nunique() if "Sector" in sect_df.columns else 0
                )
                st.metric("Unique Sectors", unique_sectors)
            with col3:
                unique_industries = (
                    sect_df["Industry"].nunique()
                    if "Industry" in sect_df.columns
                    else 0
                )
                st.metric("Unique Industries", unique_industries)

            # Sector distribution
            if "Sector" in sect_df.columns:
                st.subheader("📈 Companies by Sector")
                sector_counts = sect_df["Sector"].value_counts()
                st.bar_chart(sector_counts)

            st.subheader("Full Sector Data")
            st.dataframe(sect_df, use_container_width=True)
        else:
            st.warning("No sector data available")

    # Tab 3: NIFTY Data Analysis
    with tab3:
        st.subheader("📉 NIFTY Index Analysis")

        if st.session_state.nifty_df is not None and len(st.session_state.nifty_df) > 0:
            nifty_df = st.session_state.nifty_df

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Records", len(nifty_df))
            with col2:
                if "Close" in nifty_df.columns:
                    latest_close = nifty_df["Close"].iloc[-1]
                    st.metric("Latest Close", f"₹ {latest_close:.2f}")
            with col3:
                if "Close" in nifty_df.columns:
                    avg_close = nifty_df["Close"].mean()
                    st.metric("Avg Close", f"₹ {avg_close:.2f}")

            # NIFTY trend
            if "Date" in nifty_df.columns and "Close" in nifty_df.columns:
                st.subheader("📊 NIFTY Close Price Trend")
                st.line_chart(
                    data=nifty_df.set_index("Date")[["Close"]], use_container_width=True
                )

            st.subheader("Full NIFTY Data")
            st.dataframe(nifty_df, use_container_width=True)

            # Statistics
            st.subheader("📈 NIFTY Statistics")
            st.dataframe(nifty_df.describe(), use_container_width=True)
        else:
            st.warning("No NIFTY data available")

    if has_transactions:
        with tabs[3]:
            st.subheader("📊 Portfolio Analysis — 52-Week Trend")

            nifty_df = st.session_state.nifty_df
            if nifty_df is None or "52wkH" not in nifty_df.columns:
                st.warning(
                    "NIFTY data with 52-week metrics is required for this analysis."
                )
            else:
                threshold_pct = (
                    st.slider(
                        "Proximity threshold (% from 52-week high/low)",
                        min_value=1,
                        max_value=15,
                        value=5,
                        step=1,
                        help=(
                            "A trade is flagged when NIFTY is within "
                            "this % of its 52-week high or low."
                        ),
                    )
                    / 100.0
                )

                try:
                    buy_sell_52week_trend(
                        portdf=st.session_state.transactions_df,
                        nifty_df=nifty_df,
                        threshold_pct=threshold_pct,
                    )
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
                    logger.error(f"buy_sell_52week_trend error: {e}")

        with tabs[4]:
            st.subheader("📦 Portfolio Transaction — Trade Trends")

            portdf = st.session_state.transactions_df.copy()
            portdf = portdf.rename(
                columns={"Trade Date": "TradeDate", "Trade Type": "TradeType"}
            )
            portdf["TradeDate"] = pd.to_datetime(portdf["TradeDate"], errors="coerce")

            sect_df = st.session_state.sector_df
            if sect_df is not None and "Industry" in sect_df.columns:
                portdf = portdf.merge(
                    sect_df[["Symbol", "Industry"]], on="Symbol", how="left"
                )
            if "Industry" not in portdf.columns:
                portdf["Industry"] = "Unknown"
            portdf["Industry"] = portdf["Industry"].fillna("Unknown")

            try:
                mapgraph(portdf)
            except Exception as e:
                st.error(f"Chart rendering failed: {e}")
                logger.error(f"mapgraph error: {e}")

        with tabs[5]:
            st.subheader("💰 Portfolio Data Analysis — Dividend Income")

            portdf = st.session_state.transactions_df.copy()
            portdf = portdf.rename(
                columns={"Trade Date": "TradeDate", "Trade Type": "TradeType"}
            )
            portdf["TradeDate"] = pd.to_datetime(portdf["TradeDate"], errors="coerce")
            portdf = portdf.dropna(subset=["TradeDate"])

            cdivdf = st.session_state.dividends_df
            if cdivdf is None or cdivdf.empty:
                st.warning(
                    "Dividend data is not loaded. Please check "
                    "data/raw/ for the Corporate-Action file."
                )
            else:
                cdivdf = cdivdf.copy()
                if "SYMBOL" in cdivdf.columns:
                    cdivdf = cdivdf.rename(columns={"SYMBOL": "Symbol"})
                if "EX-DATE" in cdivdf.columns:
                    cdivdf = cdivdf.rename(columns={"EX-DATE": "EventDate"})
                cdivdf["EventDate"] = pd.to_datetime(
                    cdivdf["EventDate"], errors="coerce"
                )
                cdivdf = cdivdf.dropna(subset=["EventDate", "Dividend"])

                earliest_trade = portdf.groupby("Symbol")["TradeDate"].min().to_dict()
                mask = cdivdf.apply(
                    lambda row: (row["Symbol"] in earliest_trade)
                    and (row["EventDate"] >= earliest_trade[row["Symbol"]]),
                    axis=1,
                )
                cdiv_filtered = cdivdf[mask].copy()

                try:
                    calporttran(portdf, cdiv_filtered)
                except Exception as e:
                    st.error(f"Dividend analysis failed: {e}")
                    logger.error(f"calporttran error: {e}")


def show_about():
    """Display the about page."""
    st.header("ℹ️ About This App")

    st.markdown(
        """
    ### Project Information

    **Project:** Portfolio Management Dashboard
    **Version:** 1.0.0
    **Framework:** Streamlit
    **Python Version:** 3.8+

    ### Description

    This is a comprehensive Streamlit-based Portfolio Management application
    designed to analyze investment portfolios, track dividends, and visualize
    market trends against the NIFTY index.

    ### Features

    - **Portfolio Analysis:** Track investments and holdings
    - **Dividend Management:** View and analyze dividend information
    - **Sector Analysis:** Categorize investments by sector and industry
    - **Index Tracking:** Monitor NIFTY index performance
    - **Data Visualization:** Interactive charts and graphs

    ### Data Files Required

    Place the following CSV files in `data/raw/` folder:

    1. **Dividend-data.csv** - Dividend information
       - Columns: Symbol, Event Date/Ex Date, Dividend

    2. **clean_z_trans_sector.csv** - Sector/Industry mapping
       - Columns: Symbol, Sector, Industry

    3. **nifty.csv** - NIFTY index data
       - Columns: Date, Open, High, Low, Close, Volume

    ### Getting Started

    1. **Install Dependencies**
       ```bash
       pip install -r requirements.txt
       ```

    2. **Prepare Data Files**
       - Place CSV files in `data/raw/` folder
       - See Data Files Required section above

    3. **Run the Application**
       ```bash
       streamlit run app/main.py
       ```

    4. **Access the Dashboard**
       - Open browser to `http://localhost:8501`

    ### Data Loading

    The application automatically loads data from `data/raw/` on startup using
    utilities from `app/utils/file_loader.py`:
    - Validates file existence
    - Standardizes symbol names (uppercase)
    - Converts data types (dates, numerics)
    - Caches data for performance
    """
    )


if __name__ == "__main__":
    main()
