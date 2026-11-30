"""Page to add and delete custom wines."""

import streamlit as st

from wine_sommelier.data_loader import load_wines, load_wines_raw
from wine_sommelier.user_store import (
    StorageError,
    add_custom_wine,
    custom_wine_names,
    delete_custom_wine,
    load_user_info,
)

user_info = load_user_info()
wines = load_wines(user_info)
wines_raw = load_wines_raw()
custom_names = custom_wine_names(user_info)

st.subheader("Add a custom wine:")
new_name = st.text_input("Wine name:").strip()
new_type = st.selectbox("Wine type:", wines_raw["Type"].dropna().unique())
new_body = st.selectbox("Wine body:", wines_raw["Body"].dropna().unique())

if st.button("Add"):
    if not new_name:
        st.warning("Please enter a wine name")
    elif new_name.casefold() in [name.casefold() for name in custom_names]:
        st.warning("Name already in use, please choose another name")
    else:
        try:
            add_custom_wine(user_info, wines, new_name, new_type, new_body)
        except StorageError as err:
            st.error(str(err))
        else:
            st.toast("Wine added correctly")
            st.rerun()

st.subheader("Delete a custom wine:")
if custom_names:
    to_delete = st.selectbox("Select wine to delete", custom_names)
    if st.button("Delete custom wine"):
        try:
            delete_custom_wine(user_info, to_delete)
        except StorageError as err:
            st.error(str(err))
        else:
            st.toast(f"Successfully deleted {to_delete}!")
            st.rerun()
else:
    st.info("No custom wines available to delete yet.")