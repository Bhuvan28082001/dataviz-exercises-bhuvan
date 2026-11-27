import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data ingestion: looks next to app.py first, then ./data, then ../data
HERE = Path(__file__).parent
NAME = "world_happiness_2023.csv"
DATA = next((p for p in [HERE / NAME, HERE / "data" / NAME, HERE.parent / "data" / NAME]
             if p.exists()), None)
if DATA is None:
    st.error(f"{NAME} not found. Put it in the same folder as app.py (or in a 'data' folder).")
    st.stop()
df = pd.read_csv(DATA)
df.columns = ['Country', 'Region', 'Score', 'GDP', 'Social_Support',
              'Life_Expectancy', 'Freedom', 'Generosity', 'Corruption']

# Sidebar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)

# Filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')
global_avg = df['Score'].mean()

# KPI row
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean() - global_avg:+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1, 'Score')['Country'].values[0])

st.divider()

# Chart 1: top bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white',
             title=f'Happiest {top_n} Countries in 2023 - {selected_region}',
             height=600)
fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))
st.plotly_chart(fig, width='stretch')

st.divider()

# Chart 2 (class exercise): gap to the global average, diverging colour scale
# Midpoint = global average (gap = 0). Shows the happiest and least happy countries of the selection.
k_high = (top_n + 1) // 2
k_low = top_n // 2
gap = (pd.concat([filtered.nlargest(k_high, 'Score'), filtered.nsmallest(k_low, 'Score')])
         .drop_duplicates('Country')
         .assign(Gap=lambda d: d['Score'] - global_avg)
         .sort_values('Gap'))
limit = max(abs(gap['Gap']).max(), 0.5)          # symmetric axis so the midpoint sits in the centre

fig2 = px.bar(gap, x='Gap', y='Country', orientation='h',
              color='Gap', color_continuous_scale='RdBu', color_continuous_midpoint=0,
              range_color=[-limit, limit],
              labels={'Gap': 'Score minus global average', 'Country': ''},
              template='plotly_white',
              title=f'Gap to the global average - {selected_region}',
              height=600)
fig2.add_vline(x=0, line_dash='dash', line_color='black',
               annotation_text=f'Midpoint: global average = {global_avg:.2f}',
               annotation_position='top')
fig2.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                   xaxis=dict(range=[-limit * 1.1, limit * 1.1]),
                   coloraxis_colorbar=dict(title='Gap'))
st.plotly_chart(fig2, width='stretch')
st.caption("Blue = happier than the global average, red = less happy. Dashed line = the midpoint (global average).")

if st.button("Send balloons!"):
    st.balloons()

st.divider()
st.caption("Built with Streamlit + Plotly")