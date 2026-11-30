"""Persistence of user data (favorites and custom wines) in a JSON file.

The file is written safely and checked every time it is read, so that a
corrupted or hand-edited file never crashes the app or silently destroys
the user's data.
"""

import ast
import contextlib
import json
import os
import shutil
import time

from wine_sommelier.pairing import suggest_food

USER_INFO_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "user_info.json",
)
CUSTOM_WINE_FIELDS = ("WineID", "WineName", "Type", "Body", "Harmonize")


class StorageError(Exception):
    """Raised when the user info file cannot be saved."""


def default_info():
    """Return a fresh, empty user info dictionary.

    Returns:
        dict: Dictionary with an empty "Custom_wine" and "Favorites" list.
    """
    return {"Custom_wine": [], "Favorites": []}


def _is_int(value):
    """Check that a value is a real integer (booleans do not count).

    Args:
        value: Any value.

    Returns:
        bool: True for an ``int`` that is not a ``bool``.
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _is_valid_custom_wine(wine):
    """Check that a custom wine has all its fields with the right types.

    Args:
        wine: One entry of the "Custom_wine" list.

    Returns:
        bool: True if it is a dictionary with a numeric "WineID", text in
        the other fields, and "Harmonize" written as a list of foods.
    """
    if not isinstance(wine, dict):
        return False
    if any(field not in wine for field in CUSTOM_WINE_FIELDS):
        return False
    if not _is_int(wine["WineID"]) or not all(
        isinstance(wine[field], str) for field in CUSTOM_WINE_FIELDS[1:]
    ):
        return False
    try:
        foods = ast.literal_eval(wine["Harmonize"])
    except (ValueError, SyntaxError):
        return False
    return isinstance(foods, list) and all(isinstance(f, str) for f in foods)


def clean_user_info(data):
    """Check the shape of the user info and drop what is not valid.

    Missing keys are simply filled with empty lists. Entries of the wrong
    type, or custom wines with missing fields, are removed.

    Args:
        data: Whatever was read from the JSON file.

    Returns:
        tuple[dict, bool]: The clean user info and True if something had to
        be dropped because it was not valid.
    """
    if not isinstance(data, dict):
        return default_info(), True

    favorites = data.get("Favorites", [])
    custom = data.get("Custom_wine", [])
    if not isinstance(favorites, list) or not isinstance(custom, list):
        return default_info(), True

    clean = {
        "Custom_wine": [w for w in custom if _is_valid_custom_wine(w)],
        "Favorites": [f for f in favorites if _is_int(f)],
    }
    dropped = (
        len(clean["Custom_wine"]) != len(custom)
        or len(clean["Favorites"]) != len(favorites)
    )
    return clean, dropped


def _read_info():
    """Read the user info file and report any problem found.

    Returns:
        tuple[dict, str | None]: The usable user info (empty if the file is
        missing or unusable) and a message describing the problem, or None
        if the file is fine or does not exist yet.
    """
    if not os.path.exists(USER_INFO_PATH):
        return default_info(), None
    try:
        with open(USER_INFO_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return default_info(), "Your user_info.json file is corrupted."
    except OSError as err:
        return default_info(), f"Your user_info.json file cannot be read ({err})."
    info, dropped = clean_user_info(data)
    if dropped:
        return info, "Your user_info.json file has an unexpected structure."
    return info, None


def load_user_info():
    """Read the user info, never failing because of the file content.

    Returns:
        dict: The user info with "Custom_wine" and "Favorites" lists. If the
        file is missing, corrupted or has the wrong shape, only the valid
        part is returned (the file itself is not changed).
    """
    return _read_info()[0]


def save_user_info(user_info):
    """Write the user info to the JSON file safely.

    The data is first written to a temporary file that then replaces the
    real one, so a failure half-way cannot leave a broken file behind.

    Args:
        user_info (dict): Dictionary with "Custom_wine" and "Favorites" keys.

    Raises:
        StorageError: If the file cannot be written (permissions, full
            disk, missing folder...).
    """
    temp_path = USER_INFO_PATH + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(user_info, f, indent=4, ensure_ascii=False)
        os.replace(temp_path, USER_INFO_PATH)
    except OSError as err:
        with contextlib.suppress(OSError):
            os.remove(temp_path)
        raise StorageError(
            f"Could not save your data to {os.path.basename(USER_INFO_PATH)}"
            f" ({err}). Your last change was not saved."
        ) from err


def repair_user_info():
    """Fix a corrupted or badly shaped user info file, keeping a copy.

    If the file has a problem, the original is copied to
    ``user_info.backup-<date>-<time>.json`` and the file is rewritten with
    the valid part of its content, so nothing is lost and the next change
    does not overwrite the original silently.

    Returns:
        str | None: A message to show to the user, or None if the file was
        fine (or does not exist yet).
    """
    info, problem = _read_info()
    if problem is None:
        return None
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = USER_INFO_PATH.replace(".json", f".backup-{stamp}.json")
    try:
        shutil.copy2(USER_INFO_PATH, backup)
        save_user_info(info)
    except (OSError, StorageError) as err:
        return f"{problem} It could not be repaired automatically ({err})."
    return (
        f"{problem} A copy of the original was saved as "
        f"{os.path.basename(backup)} and the app is using only the valid "
        "data."
    )


def toggle_favorite(wine_id):
    """Add the wine to the favorites, or remove it if already there.

    Args:
        wine_id (int): ID of the wine to toggle.

    Raises:
        StorageError: If the change cannot be saved.
    """
    info = load_user_info()
    favorites = info["Favorites"]
    if wine_id in favorites:
        favorites.remove(wine_id)
    else:
        favorites.append(wine_id)
    save_user_info(info)


def custom_wine_names(user_info):
    """Return the names of the custom wines.

    Args:
        user_info (dict): The user info dictionary.

    Returns:
        list[str]: Names of all custom wines (empty if none).
    """
    return [wine["WineName"] for wine in user_info.get("Custom_wine", [])]


def add_custom_wine(user_info, wines, name, wine_type, body):
    """Create a custom wine with suggested pairings and save it.

    Args:
        user_info (dict): User info with "Custom_wine" and "Favorites".
        wines (pd.DataFrame): Full wine table, used to pick the new ID
            and to suggest food pairings.
        name (str): Name of the new wine.
        wine_type (str): Wine type, e.g. "Red".
        body (str): Wine body, e.g. "Full-bodied".

    Raises:
        StorageError: If the new wine cannot be saved.
    """
    foods, _ = suggest_food(wines, wine_type, body, 5)
    user_info.setdefault("Custom_wine", []).append({
        "WineID": int(wines["WineID"].max()) + 1,
        "WineName": name,
        "Type": wine_type,
        "Body": body,
        "Harmonize": str(foods),
    })
    save_user_info(user_info)


def delete_custom_wine(user_info, name):
    """Delete a custom wine and remove it from the favorites.

    Args:
        user_info (dict): User info with "Custom_wine" and "Favorites".
        name (str): Name of the custom wine to delete.

    Raises:
        StorageError: If the change cannot be saved.
    """
    deleted_ids = {
        wine["WineID"] for wine in user_info["Custom_wine"]
        if wine["WineName"] == name
    }
    user_info["Custom_wine"] = [
        wine for wine in user_info["Custom_wine"] if wine["WineName"] != name
    ]
    user_info["Favorites"] = [
        wine_id for wine_id in user_info["Favorites"]
        if wine_id not in deleted_ids
    ]
    save_user_info(user_info)