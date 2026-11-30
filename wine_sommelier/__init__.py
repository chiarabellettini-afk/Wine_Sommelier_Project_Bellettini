"""
wine_sommelier - the logic behind a small web app to find food pairings for
wines and explore wine ratings.

The package is organised in modules, each one with a single responsibility:

- ``data_loader``        : load and check the X-Wines CSV files, build the wine table
- ``pairing``            : suggest wines for a food and foods for a wine
- ``user_store``         : save favorites and custom wines in a JSON file
- ``rating_analytics``   : rating statistics (confidence intervals, Bayesian
                           score, vintage correlation) with numpy and scipy
- ``feature_analytics``  : ABV correlation, food by wine type, food co-occurrence
- ``ui``                 : shared Streamlit components (the only module that
                           uses Streamlit)
"""

__version__ = "0.1.0"