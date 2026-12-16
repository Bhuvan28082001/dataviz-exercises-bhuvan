"""
Lecture 10: Filters & Interactivity
World Happiness 2023 dashboard (Streamlit + Plotly)

Purpose: help a UN policy analyst see which countries lead on happiness
and which factors go along with the gap between countries.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path

# set_page_config must be the first Streamlit command in the script
st.set_page_config(page_title="World Happiness Dashboard", page_icon="😊", layout="wide")

BLUE = "#2E75B6"
FACTORS = [
    "Logged GDP per capita",
    "Social support",
    "Healthy life expectancy",
    "Freedom to make life choices",
    "Generosity",
    "Perceptions of corruption",
]


# --- Data ingestion ----------------------------------------------------------
# cache_data: Streamlit reruns the whole script on every widget interaction.
# Caching avoids re-reading the CSV from disk each time.
@st.cache_data
def load_data():
    here = Path(__file__).resolve().parent
    candidates = [
        here.parent / "data" / "world_happiness_2023.csv",
        here / "data" / "world_happiness_2023.csv",
        here / "world_happiness_2023.csv",
        here.parent / "world_happiness_2023.csv",
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        st.error("world_happiness_2023.csv not found in the repo. Upload it to a data/ folder.")
        st.stop()
    df = pd.read_csv(path)
    return df.rename(columns={
        "Country name": "Country",
        "Regional indicator": "Region",
        "Ladder score": "Happiness score",
    })


df = load_data()

# --- Title -------------------------------------------------------------------
st.title("😊 World Happiness Explorer")
st.markdown("Which countries lead on happiness, and which factors go along with the gap?")
st.caption(
    "Source: [World Happiness Report 2023](https://worldhappiness.report/) "
    f"(Gallup World Poll). This file covers {len(df)} countries."
)

# --- Sidebar: all filters in one place ---------------------------------------
# Chained: 1. Region -> 2. Countries, then 3. score range slider, 4. factor selectbox
with st.sidebar:
    st.header("Filters")

    regions = ["All regions"] + sorted(df["Region"].unique())
    selected_region = st.selectbox("Region", regions)

    if selected_region == "All regions":
        country_options = sorted(df["Country"].unique())
    else:
        country_options = sorted(df.loc[df["Region"] == selected_region, "Country"])

    # Default to the most common case: every country in the chosen region
    selected_countries = st.multiselect("Countries", country_options, default=country_options)

    if not selected_countries:
        st.warning("Select at least one country.")
        st.stop()

    # Tuple default -> two-handle range slider
    score_min = float(np.floor(df["Happiness score"].min()))
    score_max = float(np.ceil(df["Happiness score"].max()))
    score_range = st.slider("Happiness score range", score_min, score_max,
                            (score_min, score_max), step=0.1)

    st.divider()
    # Six options is too many for st.radio, so selectbox
    factor = st.selectbox("Factor to compare with happiness", FACTORS, index=0)

# --- Filter data -------------------------------------------------------------
filtered = df[
    df["Country"].isin(selected_countries)
    & df["Happiness score"].between(score_range[0], score_range[1])
]

if filtered.empty:
    st.warning("No countries match these filters. Widen the score range.")
    st.stop()

st.caption(
    f"Showing {len(filtered)} of {len(df)} countries | {selected_region} | "
    f"score {score_range[0]:.1f} to {score_range[1]:.1f} | factor: {factor}"
)

# --- KPI row -----------------------------------------------------------------
top = filtered.loc[filtered["Happiness score"].idxmax()]
bottom = filtered.loc[filtered["Happiness score"].idxmin()]
avg = filtered["Happiness score"].mean()
gap = top["Happiness score"] - bottom["Happiness score"]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Countries shown", f"{len(filtered)} / {len(df)}")
k2.metric("Average happiness score", f"{avg:.2f}",
          delta=f"{avg - df['Happiness score'].mean():+.2f} vs all countries")
k3.metric("Happiest country", top["Country"],
          delta=f"score {top['Happiness score']:.2f}", delta_arrow="off", delta_color="off")
k4.metric("Gap, highest to lowest", f"{gap:.2f}",
          delta=f"lowest: {bottom['Country']}", delta_arrow="off", delta_color="off")

st.divider()

# --- Charts ------------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    ranked = filtered.sort_values("Happiness score")
    fig1 = px.bar(
        ranked, x="Happiness score", y="Country", orientation="h",
        color_discrete_sequence=[BLUE], hover_data={"Region": True},
        title="Happiness score ranking", template="plotly_white",
    )
    fig1.update_layout(
        font=dict(family="Arial"),
        yaxis=dict(title=""),
        xaxis=dict(range=[0, ranked["Happiness score"].max() * 1.1]),
        height=min(max(360, 24 * len(ranked) + 100), 1700),
    )
    fig1.update_traces(marker_line_width=0)
    st.plotly_chart(fig1, width="stretch")

with col2:
    x, y = filtered[factor], filtered["Happiness score"]
    # Pearson r needs at least 3 points and some spread in x
    r = x.corr(y) if len(filtered) >= 3 else float("nan")
    title = f"{factor} vs happiness" + (f" (r = {r:.2f})" if pd.notna(r) else "")

    fig2 = px.scatter(
        filtered, x=factor, y="Happiness score", color="Region",
        hover_name="Country", title=title, template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    if pd.notna(r):
        slope, intercept = np.polyfit(x, y, 1)
        xs = np.array([x.min(), x.max()])
        fig2.add_trace(go.Scatter(x=xs, y=slope * xs + intercept, mode="lines",
                                  line=dict(color="grey", dash="dash"),
                                  name="Trend", hoverinfo="skip"))
    fig2.update_traces(marker=dict(size=10), selector=dict(mode="markers"))
    fig2.update_layout(font=dict(family="Arial"),
                       legend=dict(orientation="h", y=-0.25, title=""))
    st.plotly_chart(fig2, width="stretch")

st.caption(
    "Correlation is not causation. GDP is on a log scale, life expectancy is in years, "
    "the other factors are national averages between 0 and 1 (generosity is measured "
    "relative to GDP, so it can be negative)."
)

with st.expander("View filtered data"):
    st.dataframe(filtered.sort_values("Happiness score", ascending=False), hide_index=True)
