# app.py — the single entry point: streamlit run app.py
# Runs on EVERY page switch, so page config and navigation live here, once.
import streamlit as st

st.set_page_config(page_title='Superstore Performance',
                   page_icon=':material/storefront:', layout='wide')

# Sections mirror the squiggle: Monitor (what?) -> Diagnose (why?)
# Page titles are QUESTIONS, not topic labels
pg = st.navigation({
    'Monitor': [
        st.Page('app_pages/overview.py', title='How is the business performing?',
                icon=':material/monitoring:', default=True),
    ],
    'Diagnose': [
        st.Page('app_pages/products.py', title='Which products make and lose money?',
                icon=':material/category:'),
        st.Page('app_pages/discounts.py', title='How do discounts affect profit?',
                icon=':material/sell:'),
    ],
}, position='top')   # navigation on top: the sidebar is kept free for filters 

pg.run()
