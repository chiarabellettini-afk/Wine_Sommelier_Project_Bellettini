"""Shared Streamlit components used by several pages.

This is the only module of the package that uses Streamlit.
"""

import ast
import json

import streamlit as st

from wine_sommelier.data_loader import load_wines
from wine_sommelier.user_store import (
    StorageError,
    load_user_info,
    repair_user_info,
    toggle_favorite,
)

ORDER_COLUMNS = ["Btn", "DisplayName", "Type", "Body", "Harmonize", "ABV", "Rating"]


def toggle_fav(df, key):
    """Toggle the favorite status of the wine in the clicked table row.

    Used as the ``on_click`` callback of the favorites button column. If the
    change cannot be saved, the error message is kept in the session state
    and shown by ``show_user_data_notices``.

    Args:
        df (pd.DataFrame): The table that was displayed (needed to map the
            clicked row position to a WineID).
        key (str): Streamlit key of the table, used to read the clicked row
            from ``st.session_state``.
    """
    row = st.session_state[key]["row"]
    try:
        toggle_favorite(int(df.iloc[row]["WineID"]))
    except StorageError as err:
        st.session_state["storage_error"] = str(err)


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


def show_user_data_notices():
    """Repair the user data file if needed and show any pending message.

    Call it once, at the top of the app and before running the page, so that
    a corrupted ``user_info.json`` is fixed (and a copy of it kept) before
    any page reads it. The warning stays visible for the whole session.
    """
    message = repair_user_info()
    if message:
        st.session_state["user_file_warning"] = message
    if "user_file_warning" in st.session_state:
        st.warning(st.session_state["user_file_warning"])
    if "storage_error" in st.session_state:
        st.error(st.session_state.pop("storage_error"))


def show_backup_button():
    """Show a sidebar button to download a copy of the user data."""
    data = json.dumps(load_user_info(), indent=4, ensure_ascii=False)
    st.sidebar.download_button(
        "Download a backup of my data",
        data=data,
        file_name="user_info_backup.json",
        mime="application/json",
        help="Saves your favorites and custom wines in a JSON file.",
    )