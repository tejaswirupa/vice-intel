from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from vice_intel.data_loader import load_validated_dataset
from vice_intel.news_analytics import (
    count_articles_by_day,
    count_articles_by_publisher,
)
from vice_intel.news_processing import validate_news_dataframe
from vice_intel.sentiment import analyze_sentiment

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_PATH = PROJECT_ROOT / "data" / "demo" / "gta6_sentiment_sample.csv"

st.set_page_config(
    page_title="VICE INTEL | GTA VI Intelligence Hub",
    page_icon="🌴",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load synthetic GTA VI demo reactions."""
    return pd.read_csv(DATA_PATH, parse_dates=["date"])


df = load_data()


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load and validate synthetic GTA VI demo reactions."""
    return load_validated_dataset(DATA_PATH)


try:
    df = load_data()
except (FileNotFoundError, ValueError) as exc:
    st.error(f"Unable to load dashboard data: {exc}")
    st.stop()

# Page heading
st.title("🌴 VICE INTEL")
st.subheader("GTA VI Intelligence & Analytics Platform")

st.info(
    "DEMO MODE: This dashboard uses fictional example reactions, "
    "not real GTA VI community data."
)

st.divider()

# Sidebar filters
st.sidebar.title("🎮 VICE INTEL")
st.sidebar.markdown("### Filters")

selected_sentiments = st.sidebar.multiselect(
    "Select sentiment",
    options=["positive", "neutral", "negative"],
    default=["positive", "neutral", "negative"],
)

min_date = df["date"].min().date()
max_date = df["date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# Apply filters
filtered_df = df[df["sentiment"].isin(selected_sentiments)].copy()

if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    start_date, end_date = selected_dates

    filtered_df = filtered_df[filtered_df["date"].dt.date.between(start_date, end_date)]
elif isinstance(selected_dates, tuple):
    st.sidebar.info("Select an end date to complete the range.")
    filtered_df = filtered_df.iloc[0:0]

# Calculate analytics from filtered data
summary = analyze_sentiment(filtered_df)

total_reactions = len(filtered_df)

positive_pct = summary.loc[summary["sentiment"] == "positive", "percentage"].iloc[0]

neutral_pct = summary.loc[summary["sentiment"] == "neutral", "percentage"].iloc[0]

negative_pct = summary.loc[summary["sentiment"] == "negative", "percentage"].iloc[0]

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Reactions", total_reactions)
col2.metric("Positive", f"{positive_pct:.1f}%")
col3.metric("Neutral", f"{neutral_pct:.1f}%")
col4.metric("Negative", f"{negative_pct:.1f}%")

st.divider()

# Sentiment chart
st.header("📊 Sentiment Distribution")

fig = px.bar(
    summary,
    x="sentiment",
    y="count",
    color="sentiment",
    color_discrete_map={
        "positive": "#F0D393",
        "neutral": "#9FB8D0",
        "negative": "#E58C91",
    },
    labels={
        "sentiment": "Sentiment",
        "count": "Number of Reactions",
    },
    title="GTA VI Demo Sentiment Breakdown",
)

fig.update_layout(
    plot_bgcolor="#1A3E65",
    paper_bgcolor="#1A3E65",
    font_color="#F5F1E8",
    showlegend=False,
)

st.plotly_chart(fig, width="stretch")

# Sentiment trends over time
st.subheader("📈 Sentiment Trends Over Time")

if filtered_df.empty:
    st.info("No trend data available for the selected filters.")
else:
    daily_sentiment = (
        filtered_df.groupby([pd.Grouper(key="date", freq="D"), "sentiment"])
        .size()
        .reset_index(name="count")
    )

    trend_fig = px.line(
        daily_sentiment,
        x="date",
        y="count",
        color="sentiment",
        markers=True,
        color_discrete_map={
            "positive": "#F0D393",
            "neutral": "#9FB8D0",
            "negative": "#E58C91",
        },
        labels={
            "date": "Date",
            "count": "Number of Reactions",
            "sentiment": "Sentiment",
        },
    )

    trend_fig.update_layout(
        plot_bgcolor="#1A3E65",
        paper_bgcolor="#1A3E65",
        font_color="#F5F1E8",
        hovermode="x unified",
    )

    st.plotly_chart(trend_fig, width="stretch")

st.divider()

# Reactions table
st.header("🔎 Explore Community Reactions")

if filtered_df.empty:
    st.warning(
        "No reactions match your selected filters. "
        "Try changing the sentiment or date range."
    )
else:
    st.dataframe(
        filtered_df,
        width="stretch",
        hide_index=True,
    )

st.caption(f"Showing {len(filtered_df)} of {len(df)} synthetic demo reactions.")

# Download filtered dataset
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Reactions (CSV)",
    data=csv_data,
    file_name="vice_intel_filtered_reactions.csv",
    mime="text/csv",
    disabled=filtered_df.empty,
)

st.divider()

st.markdown("**VICE INTEL** | Open-source GTA VI Data Science Platform")

# --- Real GTA VI News Analytics ---

st.divider()
st.header("📰 GTA VI News Intelligence")

st.caption(
    "News metadata from GDELT. This section is separate "
    "from the synthetic sentiment demo above."
)

news_directory = Path("data/processed/gdelt")

news_files = (
    sorted(news_directory.glob("gta6_news_*.csv")) if news_directory.exists() else []
)

if not news_files:
    st.info(
        "No collected news dataset is available yet. "
        "The news collector is ready, but GDELT has "
        "been rate-limiting live requests."
    )
else:
    latest_news_file = news_files[-1]
    news_df = pd.read_csv(
        latest_news_file,
        parse_dates=["seendate", "collected_at"],
    )
    news_validation = validate_news_dataframe(news_df)

    if not news_validation["valid"]:
        st.error("News dataset validation failed.")

        for error in news_validation["errors"]:
            st.error(error)

        st.stop()

    st.metric("News articles", len(news_df))
    st.caption(f"Dataset: {latest_news_file.name}")

    publisher_counts = count_articles_by_publisher(news_df)
    daily_counts = count_articles_by_day(news_df)

    if not publisher_counts.empty:
        st.subheader("Coverage by Publisher")

        publisher_chart = px.bar(
            publisher_counts.head(10),
            x="domain",
            y="article_count",
            labels={
                "domain": "Publisher",
                "article_count": "Articles",
            },
        )
        st.plotly_chart(publisher_chart, width="stretch")

    if not daily_counts.empty:
        st.subheader("News Activity Over Time")

        daily_chart = px.line(
            daily_counts,
            x="date",
            y="article_count",
            markers=True,
            labels={
                "date": "GDELT observation date",
                "article_count": "Articles",
            },
        )
        st.plotly_chart(daily_chart, width="stretch")

    st.subheader("Collected Article Metadata")
    st.dataframe(news_df, width="stretch")
