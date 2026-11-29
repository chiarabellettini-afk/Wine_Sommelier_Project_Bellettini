"""Logic to suggest food pairings for wines."""

import ast
from collections import Counter

FOOD_CATEGORY = {
    "Beef": "Meat", "Lamb": "Meat", "Veal": "Meat", "Pork": "Meat",
    "Game Meat": "Meat", "Cured Meat": "Meat", "Cold Cuts": "Meat",
    "Barbecue": "Meat", "Grilled": "Meat",
    "Poultry": "Poultry", "Chicken": "Poultry",
    "Shellfish": "Fish & seafood", "Rich Fish": "Fish & seafood",
    "Lean Fish": "Fish & seafood", "Seafood": "Fish & seafood",
    "Fish": "Fish & seafood",
    "Maturated Cheese": "Cheese", "Soft Cheese": "Cheese",
    "Blue Cheese": "Cheese", "Hard Cheese": "Cheese", "Goat Cheese": "Cheese",
    "Pasta": "Pasta & mains", "Pizza": "Pasta & mains",
    "Risotto": "Pasta & mains", "Light Stews": "Pasta & mains",
    "Tomato Dishes": "Pasta & mains", "Spicy Food": "Pasta & mains",
    "French Fries": "Pasta & mains",
    "Vegetarian": "Vegetables", "Salad": "Vegetables", "Mushrooms": "Vegetables",
    "Sweet Dessert": "Desserts & fruit", "Fruit Dessert": "Desserts & fruit",
    "Cake": "Desserts & fruit", "Chocolate": "Desserts & fruit",
    "Cream": "Desserts & fruit", "Fruit": "Desserts & fruit",
    "Appetizer": "Snacks & drinks", "Snack": "Snacks & drinks",
    "Aperitif": "Snacks & drinks",
}
CATEGORY_COLORS = {
    "Meat": "#8E1B3A",
    "Poultry": "#E08E2B",
    "Fish & seafood": "#4A90B8",
    "Cheese": "#E3C04D",
    "Pasta & mains": "#B5651D",
    "Vegetables": "#5B9B5B",
    "Desserts & fruit": "#D77FA1",
    "Snacks & drinks": "#8A7FB8",
}

def suggest_food(wines, wine_type, wine_body, n):
    """Suggest the foods most often paired with similar wines.

    Looks at the wines with the same type and body; if there are none,
    it falls back to the wines with the same type.

    Args:
        wines (pd.DataFrame): Wine table with Type, Body and Harmonize columns.
        wine_type (str): Wine type, e.g. "Red".
        wine_body (str): Wine body, e.g. "Full-bodied".
        n (int): Number of foods to return.

    Returns:
        tuple[list[str], Counter]: The n most common foods, and the count
        of every food found.
    """
    wines = wines[wines["Harmonize"] != "N/A"]
    match = wines[(wines["Type"] == wine_type) & (wines["Body"] == wine_body)]
    if match.empty:
        match = wines[wines["Type"] == wine_type]
    all_pairings = match["Harmonize"].apply(ast.literal_eval).explode().tolist()
    food_count = Counter(all_pairings)
    top_foods = [food for food, _ in food_count.most_common(n)]
    return top_foods, food_count