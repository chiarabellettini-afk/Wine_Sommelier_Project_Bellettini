"""
Wine Sommelier - Streamlit entry point.

This file declares the pages of the app and shows the complete list of wines
below each of them; the content of each page lives in the ``pages/`` folder.

Run with:  streamlit run app.py
"""

import streamlit as st

from wine_sommelier.data_loader import DATA_DIR, missing_datasets
from wine_sommelier.ui import show_wine_list

st.set_page_config(page_title="Wine Sommelier", page_icon="🍷", layout="wide")
st.title("Wine Sommelier")

missing = missing_datasets()
if missing:
    st.error(
        f"Missing dataset file(s): {', '.join(missing)}. "
        f"Download them from the X-Wines repository and place them in "
        f"`{DATA_DIR}` (see the Setup section of the README)."
    )
    st.stop()

pages = [
    st.Page("pages/home.py", title="Home", icon="🏠", default=True),
    st.Page("pages/search_by_wine.py", title="Search by Wine", icon="🔍"),
    st.Page("pages/add_wine.py", title="Add Wine", icon="➕"),
    st.Page("pages/analytics.py", title="Analytics", icon="📊"),
]

page = st.navigation(pages)
page.run()
st.subheader("Complete list of wines:")
show_wine_list()