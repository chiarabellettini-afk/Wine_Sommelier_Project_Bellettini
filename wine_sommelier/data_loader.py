"""Loading and preparing the wine and rating tables."""

import os

import pandas as pd

from wine_sommelier.rating_analytics import compute_wine_rating_stats

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)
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


def load_ratings():
    """Load the ratings CSV.

    Returns:
        pd.DataFrame: One row per rating.
    """
    return pd.read_csv(os.path.join(DATA_DIR, RATINGS_FILE))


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
        pd.DataFrame: Full wine table with "Btn", "Rating", "DisplayName"
        and the columns produced by ``compute_wine_rating_stats``.
        "DisplayName" is the wine name, followed by the winery in brackets
        when several wines share the same name (ignoring upper/lower case
        and extra spaces), so it is always unique.
    """
    custom = pd.DataFrame(user_info.get("Custom_wine", []))
    wines = pd.concat([load_wines_raw(), custom], ignore_index=True)
    favorites = user_info.get("Favorites", [])
    wines["Btn"] = wines["WineID"].isin(favorites).map({True: "⭐", False: "☆"})

    stats = compute_wine_rating_stats(load_ratings())
    wines = wines.merge(stats, on="WineID", how="left")
    wines["Rating"] = wines["mean_rating"].round(1)

    names = wines["WineName"]
    same_name = names.str.strip().str.casefold().duplicated(keep=False)
    producer = wines["WineryName"].fillna("custom wine")
    wines["DisplayName"] = names.where(
        ~same_name, names + " (" + producer + ")"
    )
    return wines