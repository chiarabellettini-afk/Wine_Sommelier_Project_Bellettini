"""Page to look up the food pairings of a chosen wine."""

import ast

import pandas as pd
import plotly.express as px
import streamlit as st

from wine_sommelier.data_loader import load_wines
from wine_sommelier.pairing import (suggest_food, CATEGORY_COLORS, FOOD_CATEGORY)
from wine_sommelier.user_store import load_user_info

FOOD_EMOJI = {
"Beef": "🥩", "Game Meat": "🦌", "Poultry": "🍗", "Lamb": "🐑",
"Veal": "🐄", "Pasta": "🍝", "Vegetarian": "🥦", "Appetizer": "🥨",
"Shellfish": "🦐", "Snack": "🍿", "Maturated Cheese": "🧀", "Pork": "🐖",
"Soft Cheese": "🧀", "Rich Fish": "🐟", "Lean Fish": "🐟",
"Blue Cheese": "🧀", "Hard Cheese": "🧀", "Chicken": "🐔",
"Seafood": "🦞", "Sweet Dessert": "🍰", "Spicy Food": "🌶️", "Fruit": "🍎",
"Salad": "🥗", "Cured Meat": "🥓", "Fruit Dessert": "🥧", "Grilled": "🔥",
"Cake": "🎂", "Goat Cheese": "🐐", "Fish": "🐟", "Tomato Dishes": "🍅",
"Aperitif": "🥂", "Mushrooms": "🍄", "Pizza": "🍕", "Risotto": "🍚",
"Cold Cuts": "🥪", "Light Stews": "🍲", "Barbecue": "🍖", "Cream": "🥛",
"Chocolate": "🍫", "French Fries": "🍟",
}

def format_food_list(foods):
    """Join foods into a readable sentence fragment, with an emoji each.

    Args:
        foods (list[str]): Food names.

    Returns:
        str: e.g. "🥩 beef, 🐑 lamb and 🍝 pasta"; a single food is returned
        with its emoji, and an empty list gives an empty string.
    """
    foods = [f"{FOOD_EMOJI.get(food, '🍽️')} {food.lower()}" for food in foods]
    if len(foods) > 1:
        return ", ".join(foods[:-1]) + " and " + foods[-1]
    return foods[0] if foods else ""


def build_pairings_chart(food_count):
    """Create a bar chart of how often each food is paired.

    Args:
        food_count (collections.Counter): Count of every food found.

    Returns:
        plotly.graph_objects.Figure: The bar chart, sorted by count and
        coloured by food category.
    """
    data = pd.DataFrame(food_count.most_common(), columns=["Food", "Count"])
    data["Category"] = data["Food"].map(FOOD_CATEGORY)
    fig = px.bar(
        data,
        x="Food",
        y="Count",
        color="Category",
        color_discrete_map=CATEGORY_COLORS,
        category_orders={"Food": data["Food"].tolist()},
    )
    fig.update_traces(
        hovertemplate="<b>Food </b>%{x}<br><b>Count </b>%{y}<extra></extra>"
    )
    return fig


user_info = load_user_info()
wines = load_wines(user_info)

st.subheader("Search by wine")
selected_name = st.selectbox("Select wine", wines["DisplayName"].unique())
wine_row = wines[wines["DisplayName"] == selected_name].iloc[0]
selected_wine = wine_row["WineName"]
wine_row = wines[wines["WineName"] == selected_wine].iloc[0]

harmonize = wine_row["Harmonize"]
with st.container(border=True):
    if isinstance(harmonize, str) and harmonize != "N/A":
        st.write(f"Recommended food pairings for {selected_wine}:")
        st.markdown(f"##### {format_food_list(ast.literal_eval(harmonize))}")
    else:
        st.write(f"No food pairings available for {selected_wine}")

st.subheader(
    f"{wine_row['Type']} wines with {wine_row['Body'].lower()} body "
    "are usually paired with:"
)
_, food_count = suggest_food(wines, wine_row["Type"], wine_row["Body"], 100)
with st.expander("", expanded=True):
    st.plotly_chart(build_pairings_chart(food_count), use_container_width=True)