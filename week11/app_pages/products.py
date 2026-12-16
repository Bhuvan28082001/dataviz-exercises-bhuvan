# products.py: Diagnose page. WHY did margin slip? Down one level: sub-categories
import plotly.express as px
import streamlit as st
from utils import load_data, tidy, BLUE, ORANGE, DIVERGING

df = load_data()
y0, y1 = int(df['order_year'].min()), int(df['order_year'].max())
period = f'{y0} to {y1}'

st.title('Which products make and lose money?')
st.caption(f'Sub-categories, all regions, {period}. Margin = total profit / total sales.')

sub = (df.groupby(['category', 'sub_category'])[['sales', 'profit']].sum()
         .reset_index())
sub['margin'] = sub['profit'] / sub['sales']
losers = sub[sub['profit'] < 0]
worst = sub.loc[sub['profit'].idxmin()]

# KPI band: how many lose money, how much, and the worst one
c1, c2, c3 = st.columns(3)
c1.metric('Loss-makers', f'{len(losers)} of {len(sub)}', border=True,
          help='Sub-categories with negative total profit')
c2.metric('Profit lost', f"${-losers['profit'].sum():,.0f}", border=True,
          help='Sum of the losses of all loss-making sub-categories')
if len(losers):
    c3.metric('Biggest loss', worst['sub_category'], f"-${-worst['profit']:,.0f}",
              delta_color='orange', border=True)
else:
    c3.metric('Biggest loss', 'None', border=True)

tab_sub, tab_region = st.tabs(['Sub-categories', 'Category × region'])

with tab_sub:
    d = sub.sort_values('profit')
    d['result'] = d['profit'].ge(0).map({True: 'Profit', False: 'Loss'})
    fig = px.bar(d, x='profit', y='sub_category', orientation='h', color='result',
                 color_discrete_map={'Profit': BLUE, 'Loss': ORANGE},
                 title=f'Total profit by sub-category, {period}')
    fig.update_xaxes(tickprefix='$', tickformat=',.0f', title=None)
    fig.update_yaxes(title=None)
    fig.update_layout(showlegend=False)
    st.plotly_chart(tidy(fig, 520), width='stretch')

with tab_region:
    cr = df.groupby(['category', 'region'])[['sales', 'profit']].sum()
    margin = (cr['profit'] / cr['sales']).unstack('region')
    fig = px.imshow(margin, text_auto='.1%', aspect='auto',
                    color_continuous_scale=DIVERGING, color_continuous_midpoint=0,
                    labels={'color': 'Margin', 'x': '', 'y': ''},
                    title=f'Profit margin by category and region, {period}')
    fig.update_coloraxes(colorbar_tickformat='.0%')
    st.plotly_chart(tidy(fig, 360), width='stretch')
