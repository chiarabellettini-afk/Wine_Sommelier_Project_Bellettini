"""Loading and preparing the wine and rating tables."""

import os

import pandas as pd

from wine_sommelier.rating_analytics import compute_wine_rating_stats

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)
WINES_FILE = "XWines_Test_100_wines.csv"
RATINGS_FILE = "XWines_Test_1K_ratings.csv"


"""Loading and preparing the wine and rating tables."""

import os

import pandas as pd

from wine_sommelier.rating_analytics import compute_wine_rating_stats

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)
WINES_FILE = "XWines_Test_100_wines.csv"
RATINGS_FILE = "XWines_Test_1K_ratings.csv"
WINE_COLUMNS = [
    "WineID", "WineName", "Type", "Body", "ABV", "Harmonize", "WineryName",
]
RATING_COLUMNS = ["WineID", "Rating", "Vintage", "Date"]


class DataError(Exception):
    """Raised when a dataset file is missing, unreadable or incomplete."""


def _read_csv(filename, required_columns):
    """Read a dataset file and check that it is usable.

    Args:
        filename (str): Name of the CSV file inside the data folder.
        required_columns (list[str]): Columns the app needs.

    Returns:
        pd.DataFrame: The table read from the file.

    Raises:
        DataError: If the file is missing, cannot be read as a CSV, has no
            rows, or lacks some of the required columns.
    """
    path = os.path.join(DATA_DIR, filename)
    try:
        table = pd.read_csv(path)
    except FileNotFoundError as err:
        raise DataError(
            f"{filename} was not found in the data folder."
        ) from err
    except (pd.errors.ParserError, UnicodeDecodeError) as err:
        raise DataError(f"{filename} is not a valid CSV file.") from err
    except (pd.errors.EmptyDataError, OSError) as err:
        raise DataError(f"{filename} is empty or cannot be read.") from err
    missing = [col for col in required_columns if col not in table.columns]
    if missing:
        raise DataError(
            f"{filename} is missing the column(s): {', '.join(missing)}."
        )
    if table.empty:
        raise DataError(f"{filename} contains no rows.")
    return table


def dataset_problems():
    """Check both dataset files and describe every problem found.

    Returns:
        list[str]: One message per problem (empty if everything is fine).
    """
    problems = []
    for filename, columns in (
        (WINES_FILE, WINE_COLUMNS),
        (RATINGS_FILE, RATING_COLUMNS),
    ):
        try:
            _read_csv(filename, columns)
        except DataError as err:
            problems.append(str(err))
    return problems


def load_ratings():
    """Load the ratings CSV.

    Returns:
        pd.DataFrame: One row per rating.

    Raises:
        DataError: If the file is missing or does not have the right format.
    """
    return _read_csv(RATINGS_FILE, RATING_COLUMNS)


def load_wines_raw():
    """Load the base wines CSV.

    Returns:
        pd.DataFrame: One row per wine.

    Raises:
        DataError: If the file is missing or does not have the right format.
    """
    return _read_csv(WINES_FILE, WINE_COLUMNS)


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

    Raises:
        DataError: If a dataset file is missing or does not have the right
            format.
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