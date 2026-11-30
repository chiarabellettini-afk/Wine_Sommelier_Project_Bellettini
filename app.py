"""
Wine Sommelier - Streamlit entry point.

This file checks the data, declares the pages of the app and shows the
complete list of wines below each of them; the content of each page lives in
the ``pages/`` folder.

Run with:  streamlit run app.py
"""

import streamlit as st

from wine_sommelier.data_loader import DATA_DIR, dataset_problems
from wine_sommelier.ui import (
    show_backup_button,
    show_user_data_notices,
    show_wine_list,
)

st.set_page_config(page_title="Wine Sommelier", page_icon="🍷", layout="wide")
st.title("Wine Sommelier")

problems = dataset_problems()
if problems:
    for problem in problems:
        st.error(problem)
    st.info(
        "Download the X-Wines test files from the repository and place them "
        f"in `{DATA_DIR}` (see the Setup section of the README)."
    )
    st.stop()

pages = [
    st.Page("pages/home.py", title="Home", icon="🏠", default=True),
    st.Page("pages/search_by_wine.py", title="Search by Wine", icon="🔍"),
    st.Page("pages/add_wine.py", title="Add Wine", icon="➕"),
    st.Page("pages/analytics.py", title="Analytics", icon="📊"),
]

page = st.navigation(pages)
show_backup_button()
show_user_data_notices()
page.run()
st.subheader("Complete list of wines:")
show_wine_list()