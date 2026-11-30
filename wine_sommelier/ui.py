"""Shared Streamlit components used by several pages.

This is the only module of the package that uses Streamlit.
"""

import ast

import streamlit as st

from wine_sommelier.data_loader import load_wines
from wine_sommelier.user_store import load_user_info, toggle_favorite

ORDER_COLUMNS = ["Btn", "DisplayName", "Type", "Body", "Harmonize", "Rating"]


def toggle_fav(df, key):
    """Toggle the favorite status of the wine in the clicked table row.

    Used as the ``on_click`` callback of the favorites button column.

    Args:
        df (pd.DataFrame): The table that was displayed (needed to map the
            clicked row position to a WineID).
        key (str): Streamlit key of the table, used to read the clicked row
            from ``st.session_state``.
    """
    row = st.session_state[key]["row"]
    toggle_favorite(int(df.iloc[row]["WineID"]))


def build_config(df, key):
    """Build the column configuration for a wine table.

    Args:
        df (pd.DataFrame): The table that will be displayed.
        key (str): Unique Streamlit key for the table's button column.

    Returns:
        dict: Column configuration to pass to ``st.dataframe``.
    """
    return {
        "DisplayName": st.column_config.TextColumn("Wine Name"),
        "Btn": st.column_config.ButtonColumn(
            " ", on_click=toggle_fav, args=(df, key), key=key
        ),
        "Harmonize": st.column_config.ListColumn(
            "All suggested pairings", width="large"
        ),
    }


def show_wine_table(df, key):
    """Display a wine table with the favorites button and the pairings.

    The original table is not modified: the pairings are turned into real
    lists only for the display, so that Streamlit shows them as labels.

    Args:
        df (pd.DataFrame): Wine table (or a filtered part of it), as returned
            by ``load_wines``.
        key (str): Unique Streamlit key for this table. Every table shown in
            the same run of the app needs a different key.
    """
    foods = df["Harmonize"].apply(
        lambda h: ast.literal_eval(h) if isinstance(h, str) and h != "N/A" else []
    )
    st.dataframe(
        df.assign(Harmonize=foods),
        column_config=build_config(df, key),
        column_order=ORDER_COLUMNS,
        hide_index=True,
    )


def show_wine_list():
    """Show the complete wine table in an expander, to put below any page."""
    wines = load_wines(load_user_info())
    with st.expander("Complete list of wines"):
        show_wine_table(wines, key="fav_panel")