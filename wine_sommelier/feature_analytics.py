"""Relationships between wine features (ABV, body, grapes, ...) and ratings."""

import ast
from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats


def build_feature_table(wines):
    """Select the wines that have both an alcohol content and ratings.

    Args:
        wines (pd.DataFrame): Output of ``load_wines`` (it already contains
            the rating statistics).

    Returns:
        pd.DataFrame: Columns "DisplayName", "Type", "ABV", "mean_rating" and
        "rating_count". Wines without ABV or without ratings (for example
        custom wines) are left out.
    """
    columns = ["DisplayName", "Type", "ABV", "mean_rating", "rating_count"]
    return wines.dropna(subset=["ABV", "mean_rating"])[columns]


def spearman_test(x, y):
    """Spearman correlation between two columns, ignoring missing rows.

    Args:
        x (pd.Series): First variable.
        y (pd.Series): Second variable.

    Returns:
        tuple[float, float, int]: rho, p-value and number of rows used.
    """
    data = pd.concat([x, y], axis=1).dropna()
    if len(data) < 3:
        return np.nan, np.nan, len(data)
    res = stats.spearmanr(data.iloc[:, 0], data.iloc[:, 1])
    return float(res.statistic), float(res.pvalue), len(data)


def add_wine_age(ratings):
    """Add the age of the wine (in years) at the time it was rated.

    Args:
        ratings (pd.DataFrame): Ratings table with "Vintage" and "Date".

    Returns:
        pd.DataFrame: Copy of the table with a numeric "Age" column.
        Non-vintage wines and negative ages become NaN.
    """
    data = ratings.copy()
    year = pd.to_datetime(data["Date"], errors="coerce").dt.year
    data["Age"] = year - pd.to_numeric(data["Vintage"], errors="coerce")
    data.loc[data["Age"] < 0, "Age"] = np.nan
    return data


def food_cooccurrence(wines, top_n=12):
    """Count how often the most common foods are recommended together.

    Args:
        wines (pd.DataFrame): Wine table with a "Harmonize" column.
        top_n (int): Number of most common foods to keep.

    Returns:
        pd.DataFrame: Symmetric matrix (foods x foods) with the number of
        wines that list both foods. The diagonal is NaN.
    """
    lists = (
        wines["Harmonize"].dropna().loc[lambda s: s != "N/A"]
        .apply(ast.literal_eval)
    )
    top = [f for f, _ in Counter(f for foods in lists for f in foods)
           .most_common(top_n)]
    position = {food: i for i, food in enumerate(top)}
    counts = np.zeros((len(top), len(top)))
    for foods in lists:
        for a, b in combinations(sorted(set(foods) & set(top)), 2):
            counts[position[a], position[b]] += 1
            counts[position[b], position[a]] += 1
    np.fill_diagonal(counts, np.nan)
    matrix = pd.DataFrame(counts, index=top, columns=top)
    return matrix


def food_by_wine_type(wines, types, top_n=10, as_share=True):
    """Count how often each food is paired with each wine type.

    Args:
        wines (pd.DataFrame): Wine table with "Type" and "Harmonize" columns.
        types (list[str]): Wine types to include (they become the columns).
        top_n (int): Number of foods to keep, the most common ones among the
            selected wines.
        as_share (bool): If True, each cell is the share of the wines of that
            type that list the food (0 to 1); otherwise the number of wines.

    Returns:
        pd.DataFrame: Foods (rows) by wine types (columns). Column names
        include the number of wines of that type, e.g. "Red (53 wines)".
        Wines without food pairings are ignored.
    """
    data = wines[wines["Type"].isin(types)].dropna(subset=["Harmonize"])
    data = data[data["Harmonize"] != "N/A"].copy()
    data["Food"] = data["Harmonize"].apply(ast.literal_eval)
    data = data.explode("Food")
    top = data["Food"].value_counts().head(top_n).index
    counts = (
        data.groupby(["Food", "Type"]).size().unstack(fill_value=0)
        .reindex(index=top, columns=types, fill_value=0)
    )
    sizes = wines[wines["Type"].isin(types)].groupby("Type").size()
    sizes = sizes.reindex(types, fill_value=0)
    if as_share:
        counts = counts / sizes.where(sizes > 0)
    counts.columns = [f"{t} ({sizes[t]} wines)" for t in types]
    return counts