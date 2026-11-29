"""Analytics page: rating statistics, vintage correlation and charts."""

import pandas as pd
import plotly.express as px
import streamlit as st

from wine_sommelier.data_loader import load_ratings, load_wines, load_wines_raw
from wine_sommelier.feature_analytics import (
    add_wine_age,
    build_feature_table,
    food_cooccurrence,
    spearman_test,
    food_by_wine_type
)
from wine_sommelier.rating_analytics import (
    analyze_vintage_correlation,
    compute_wine_rating_stats,
)
from wine_sommelier.user_store import load_user_info


STATS_COLUMNS = [
    "WineName",
    "rating_count",
    "mean_rating",
    "bayesian_score",
    "ci_low",
    "ci_high",
]
TOP_N = 15


def build_rating_distribution(ratings):
    """Create a histogram of all the ratings.

    Args:
        ratings (pd.DataFrame): Ratings table with a "Rating" column.

    Returns:
        plotly.graph_objects.Figure: The histogram.
    """
    fig = px.histogram(ratings, x="Rating", color_discrete_sequence=["#ffc300"])
    fig.update_layout(yaxis_title="Number of ratings", bargap=0.1)
    return fig


def build_top_wines_chart(wines, top_n=TOP_N):
    """Plot the best wines by Bayesian score with 95% confidence intervals.

    Args:
        wines (pd.DataFrame): Wine table with the columns produced by
            ``compute_wine_rating_stats``.
        top_n (int): Number of wines to show.

    Returns:
        plotly.graph_objects.Figure: Dot plot of the mean rating with
        horizontal error bars.
    """
    data = (
        wines.dropna(subset=["bayesian_score", "ci_low", "ci_high"])
        .nlargest(top_n, "bayesian_score")
        .sort_values("bayesian_score")
    )
    fig = px.scatter(
        data,
        x="mean_rating",
        y="WineName",
        error_x=data["ci_high"] - data["mean_rating"],
        error_x_minus=data["mean_rating"] - data["ci_low"],
        hover_data=["rating_count", "bayesian_score"],
    )
    fig.update_layout(xaxis_title="Mean rating (95% CI)", yaxis_title="")
    return fig

def build_food_type_heatmap(matrix, as_share=True):
    """Heatmap of the foods paired with each wine type.

    Args:
        matrix (pd.DataFrame): Output of ``food_by_wine_type``.
        as_share (bool): Whether the cells are shares (shown as
            percentages) or counts.

    Returns:
        plotly.graph_objects.Figure: Foods by wine type, with the value
        written in each cell and darker cells for higher values.
    """
    fig = px.imshow(
        matrix,
        text_auto=".0%" if as_share else ".0f",
        color_continuous_scale=["#F6E7EB", "#8E1B3A"],
        zmin=0,
        aspect="auto",
    )
    fig.update_xaxes(side="top")
    fig.update_coloraxes(showscale=False)
    fig.update_layout(xaxis_title="", yaxis_title="", height=80 + 40 * len(matrix))
    return fig

def build_abv_chart(table):
    """Scatter plot of alcohol content against mean rating.

    Args:
        table (pd.DataFrame): Output of ``build_feature_table``.

    Returns:
        plotly.graph_objects.Figure: One point per wine, coloured by wine
        type and sized by the number of ratings. Wines above ``MAX_ABV`` are
        left out so that one extreme value does not squash the plot.
    """
    data = table[table["ABV"] <= MAX_ABV]
    fig = px.scatter(
        data,
        x="ABV",
        y="mean_rating",
        color="Type",
        color_discrete_map=WINE_COLORS,
        category_orders={"Type": list(WINE_COLORS)},
        size="rating_count",
        hover_name="WineName",
    )
    fig.update_traces(marker_line_width=1, marker_line_color="rgba(0, 0, 0, 0.4)")
    fig.update_layout(xaxis_title="Alcohol (ABV %)", yaxis_title="Mean rating")
    return fig


def build_cooccurrence_heatmap(wines):
    """Heatmap of the foods most often recommended together.

    Args:
        wines (pd.DataFrame): Wine table with a "Harmonize" column.

    Returns:
        plotly.graph_objects.Figure: Foods x foods heatmap with the number
        of wines recommending both.
    """
    fig = px.imshow(
        food_cooccurrence(wines),
        text_auto=".0f",
        color_continuous_scale="Purples",
    )
    fig.update_layout(coloraxis_colorbar_title="Wines")
    return fig

user_info = load_user_info()
wines = load_wines(user_info)
ratings = load_ratings()
vintage_corr = analyze_vintage_correlation(ratings)
raw_wines = load_wines_raw()
feature_table = build_feature_table(raw_wines, compute_wine_rating_stats(ratings))
rated = add_wine_age(ratings)

CORR_LABELS = {
    "ABV": "Alcohol (ABV)",
    "Body_level": "Body",
    "Acidity_level": "Acidity",
    "n_grapes": "No. of grapes",
    "n_pairings": "No. of food pairings",
    "n_vintages": "No. of vintages",
    "mean_rating": "Mean rating",
}
AGE_BINS = [-1, 5, 10, 20, 100]
AGE_LABELS = ["0-5 years", "6-10 years", "11-20 years", "20+ years"]
MAX_ABV = 25
WINE_COLORS = {
    "Red": "#8E1B3A",
    "White": "#E3D36B",
    "Rosé": "#F4A6B8",
    "Sparkling": "#C9D6A3",
    "Dessert": "#E08E2B",
    "Dessert/Port": "#A0522D",
}


st.title("Analytics")
st.subheader("Distribution of ratings")
st.plotly_chart(build_rating_distribution(ratings), use_container_width=True)

st.subheader("A statistical analysis on ratings")

with st.expander("Rating & Vintage Statistical Insights"):
    st.write(
        f"Vintage vs. Rating Spearman $\\rho$: **{vintage_corr['rho']:.3f}** "
        f"(p-value: **{vintage_corr['p_value']:.4f}**, n = {vintage_corr['n']})"
    )
    st.dataframe(
        wines[STATS_COLUMNS].dropna(subset=["bayesian_score"]),
        hide_index=True,
    )

st.subheader(f"Top {TOP_N} wines by Bayesian score")
st.caption(
    "Dots show the mean rating, bars the 95% confidence interval. Wines with "
    "few ratings have wide intervals."
)
st.plotly_chart(build_top_wines_chart(wines), use_container_width=True)

st.subheader("Which foods go with which wine type?")

chosen_types = st.multiselect(
    "Wine types", list(WINE_COLORS), default=list(WINE_COLORS)
)
col_foods, col_mode = st.columns(2)
n_foods = col_foods.slider("Foods shown", 5, 15, 10)
mode = col_mode.radio(
    "Show", ["Share of wines", "Number of wines"], horizontal=True
)

if chosen_types:
    as_share = mode == "Share of wines"
    matrix = food_by_wine_type(raw_wines, chosen_types, n_foods, as_share)
    st.plotly_chart(
        build_food_type_heatmap(matrix, as_share), width="stretch"
    )
    st.caption(
        "Each cell shows how many of the wines of that type list the food "
        "as a good pairing."
    )
else:
    st.info("Select at least one wine type.")

st.header("Beyond the ratings: what do wines have in common?")

st.subheader("Do stronger wines get better ratings?")
rho, p_value, n = spearman_test(feature_table["ABV"], feature_table["mean_rating"])
st.caption(
    f"Spearman ρ = {rho:.2f} (p = {p_value:.4f}, n = {n} wines). "
    f"Wines above {MAX_ABV}% ABV are not shown."
)
st.plotly_chart(build_abv_chart(feature_table), use_container_width=True)

st.subheader("Which foods are recommended together?")
st.plotly_chart(build_cooccurrence_heatmap(raw_wines), use_container_width=True)

