"""Loading and preparing the wine and rating tables."""

import os

import pandas as pd
import streamlit as st

from wine_sommelier.rating_analytics import compute_wine_rating_stats
from wine_sommelier.user_store import toggle_favorite

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
WINES_FILE = "XWines_Test_100_wines.csv"
RATINGS_FILE = "XWines_Test_1K_ratings.csv"


def missing_datasets():
    """List the dataset files that are not present in the data folder.

    Returns:
        list[str]: Names of the missing CSV files (empty if all are found).
    """
    return [
        name for name in (WINES_FILE, RATINGS_FILE)
        if not os.path.exists(os.path.join(DATA_DIR, name))
    ]


@st.cache_data
def load_ratings():
    """Load the ratings CSV.

    Returns:
        pd.DataFrame: One row per rating.
    """
    return pd.read_csv(os.path.join(DATA_DIR, RATINGS_FILE))


@st.cache_data
def load_wines_raw():
    """Load the base wines CSV.

    Returns:
        pd.DataFrame: One row per wine.
    """
    return pd.read_csv(os.path.join(DATA_DIR, WINES_FILE))


def load_wines(user_info):
    """Combine base wines, custom wines, favorite icons and rating stats.

    Args:
        user_info (dict): User info with "Custom_wine" and "Favorites".

    Returns:
        pd.DataFrame: Full wine table with "Btn", "Rating" and the
        columns produced by ``compute_wine_rating_stats``.
    """
    custom = pd.DataFrame(user_info.get("Custom_wine", []))
    wines = pd.concat([load_wines_raw(), custom], ignore_index=True)
    favorites = user_info.get("Favorites", [])
    wines["Btn"] = wines["WineID"].isin(favorites).map({True: "⭐", False: "☆"})

    stats = compute_wine_rating_stats(load_ratings())
    wines = wines.merge(stats, on="WineID", how="left")
    wines["Rating"] = wines["mean_rating"].round(1)
    return wines

ORDER_COLUMNS = ["Btn", "WineName", "Type", "Body", "Harmonize", "Rating"]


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