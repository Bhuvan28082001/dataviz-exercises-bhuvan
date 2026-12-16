# discounts.py: Diagnose page, one level deeper (order line). Task 2: KPI band only
import streamlit as st
from utils import load_data, tone

df = load_data()
y0, y1 = int(df['order_year'].min()), int(df['order_year'].max())

st.title('How do discounts affect profit?')
st.caption(f'All order lines, {y0} to {y1}. Discounted = discount above 0%; '
           'margin = total profit / total sales.')

disc = df[df['discount'] > 0]
full = df[df['discount'] == 0]

share = disc['sales'].sum() / df['sales'].sum()
m_disc = disc['profit'].sum() / disc['sales'].sum()
m_full = full['profit'].sum() / full['sales'].sum()
gap_pp = (m_disc - m_full) * 100
n_loss = int((df['profit'] < 0).sum())

c1, c2, c3 = st.columns(3)
c1.metric('Sales sold at a discount', f'{share:.0%}', border=True,
          help='Sales on order lines with a discount, as a share of all sales')
c2.metric('Margin on discounted lines', f'{m_disc:.1%}',
          f'{gap_pp:+.1f} pp vs full price ({m_full:.1%})',
          delta_color=tone(gap_pp), border=True)
c3.metric('Loss-making order lines', f'{n_loss:,}', border=True,
          help=f'Order lines with negative profit, out of {len(df):,} in total')
