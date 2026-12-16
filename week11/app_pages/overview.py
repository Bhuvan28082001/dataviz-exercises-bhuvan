# overview.py: Monitor page. WHAT happened? KPIs first, then three sideways tabs
import plotly.express as px
import streamlit as st
from utils import load_data, kpis, tone, tidy, BLUE, ORANGE, GREY, DIVERGING

df = load_data()
latest = int(df['order_year'].max())
prev = latest - 1
cur, old = df[df['order_year'] == latest], df[df['order_year'] == prev]

# 1. the question + caption (what is compared, which period)
st.title('How is the business performing?')
st.caption(f'{latest} compared with {prev}, all regions and categories. '
           'Margin = total profit / total sales.')

# 2. KPI band: value, change vs last year, trend behind the number
k_cur, k_old = kpis(cur), kpis(old)
monthly = (df.groupby('order_month')
             .agg(sales=('sales', 'sum'), profit=('profit', 'sum'),
                  orders=('order_id', 'nunique')))
monthly['margin'] = monthly['profit'] / monthly['sales']

change = {m: k_cur[m] / k_old[m] - 1 for m in ('sales', 'profit', 'orders')}
margin_pp = (k_cur['margin'] - k_old['margin']) * 100       # percentage points

cards = [
    ('Sales',  f"${k_cur['sales']:,.0f}",  change['sales'],  f"{change['sales']:+.1%} vs {prev}",  'sales'),
    ('Profit', f"${k_cur['profit']:,.0f}", change['profit'], f"{change['profit']:+.1%} vs {prev}", 'profit'),
    ('Margin', f"{k_cur['margin']:.1%}",   margin_pp,        f"{margin_pp:+.1f} pp vs {prev}",     'margin'),
    ('Orders', f"{k_cur['orders']:,}",     change['orders'], f"{change['orders']:+.1%} vs {prev}", 'orders'),
]
for col, (label, value, delta, text, series) in zip(st.columns(4), cards):
    with col:
        st.metric(label, value, text, delta_color=tone(delta), border=True,
                  chart_data=monthly[series], chart_type='area')

# 3. tabs: same question, different angle
tab_time, tab_where, tab_who = st.tabs(['Over time', 'Where', 'Who'])

with tab_time:
    m = (df[df['order_year'].isin([prev, latest])]
           .assign(month=lambda d: d['order_date'].dt.month,
                   year=lambda d: d['order_year'].astype(str))
           .groupby(['year', 'month'], as_index=False)['sales'].sum())
    fig = px.line(m, x='month', y='sales', color='year', markers=True,
                  color_discrete_map={str(latest): BLUE, str(prev): GREY},
                  labels={'sales': 'Sales', 'month': '', 'year': ''},
                  title=f'Monthly sales, {latest} vs {prev}')
    fig.update_xaxes(tickvals=list(range(1, 13)),
                     ticktext=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                               'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
    fig.update_yaxes(tickprefix='$', tickformat=',.0f')
    st.plotly_chart(tidy(fig), width='stretch')

with tab_where:                                   # Task 1
    left, right = st.columns([2, 1])              # left wider

    # --- left: choropleth of margin by state, latest year
    by_state = (cur.groupby(['state', 'state_code'])[['sales', 'profit']].sum()
                   .reset_index())
    by_state['margin'] = by_state['profit'] / by_state['sales']
    fig_map = px.choropleth(
        by_state, locations='state_code', locationmode='USA-states', scope='usa',
        color='margin', color_continuous_scale=DIVERGING,
        color_continuous_midpoint=0,              # white = break-even
        hover_name='state',
        hover_data={'state_code': False, 'margin': ':.1%',
                    'sales': ':$,.0f', 'profit': ':$,.0f'},
        title=f'Profit margin by state, {latest}')
    fig_map.update_layout(coloraxis_colorbar={'title': 'Margin', 'tickformat': '.0%'})
    left.plotly_chart(tidy(fig_map), width='stretch')

    # --- right: margin by region, sorted, blue = profit, orange = loss
    by_region = (cur.groupby('region')[['sales', 'profit']].sum().reset_index()
                    .assign(margin=lambda d: d['profit'] / d['sales'])
                    .sort_values('margin'))       # ascending: best ends up on top
    by_region['result'] = by_region['margin'].ge(0).map({True: 'Profit', False: 'Loss'})
    fig_reg = px.bar(by_region, x='margin', y='region', orientation='h',
                     color='result',
                     color_discrete_map={'Profit': BLUE, 'Loss': ORANGE},
                     title=f'Profit margin by region, {latest}')
    fig_reg.update_traces(texttemplate='%{x:.1%}', textposition='outside',
                          cliponaxis=False)
    fig_reg.update_xaxes(tickformat='.0%', title=None)
    fig_reg.update_yaxes(title=None)
    fig_reg.update_layout(showlegend=False)
    right.plotly_chart(tidy(fig_reg), width='stretch')

with tab_who:
    top = cur.groupby('customer_name')['profit'].sum().nlargest(10).sort_values()
    fig = px.bar(x=top.values, y=top.index, orientation='h',
                 labels={'x': 'Profit', 'y': ''},
                 title=f'Top 10 customers by profit, {latest}')
    fig.update_traces(marker_color=BLUE)
    fig.update_xaxes(tickprefix='$', tickformat=',.0f')
    st.plotly_chart(tidy(fig), width='stretch')
    st.caption(f"These 10 customers account for {top.sum() / k_cur['profit']:.0%} "
               f'of all {latest} profit.')
