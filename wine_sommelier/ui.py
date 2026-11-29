from wine_sommelier.user_store import toggle_favorite
import streamlit as st
ORDER_COLUMNS = ["Btn", "WineName", "Type", "Body", "Harmonize", "ABV", "Rating"]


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
        "WineName": st.column_config.TextColumn("Wine Name"),
        "Btn": st.column_config.ButtonColumn(
            " ", on_click=toggle_fav, args=(df, key), key=key,
        
        ),
        "Harmonize": st.column_config.ListColumn("All suggested pairings", width="large")

    }