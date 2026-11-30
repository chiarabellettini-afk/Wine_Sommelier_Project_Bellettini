"""Home page: suggest wines to pair with a chosen food."""

import ast

import streamlit as st

from wine_sommelier.data_loader import load_wines, load_wines_raw
from wine_sommelier.ui import show_wine_table
from wine_sommelier.user_store import load_user_info


def has_food(harmonize, food):
    """Check whether a wine's pairing list contains a given food.

    Args:
        harmonize (str): String representation of a list of foods,
            e.g. "['Beef', 'Lamb']". Missing values or "N/A" never match.
        food (str): Food to look for.

    Returns:
        bool: True if the food is in the wine's pairing list.
    """
    if not isinstance(harmonize, str) or harmonize == "N/A":
        return False
    return food in ast.literal_eval(harmonize)


user_info = load_user_info()
wines = load_wines(user_info)
all_food = (
    load_wines_raw()["Harmonize"]
    .dropna()
    .apply(ast.literal_eval)
    .explode()
    .unique()
    .tolist()
)

st.subheader("Search pairings by food:")
selected_food = st.selectbox("Select food", all_food)
suggested_wines = wines[wines["Harmonize"].apply(has_food, food=selected_food)]

st.write(f"Suggested wines to pair with **{selected_food.lower()}**:")
show_wine_table(suggested_wines, key="fav_home")