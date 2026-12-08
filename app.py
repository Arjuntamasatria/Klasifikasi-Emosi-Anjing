import streamlit as st

from core import ui

ui.setup("Baca Emosi Anjing")

nav = st.navigation([st.Page("views/beranda.py", title="Baca emosi", default=True)], position="hidden")
nav.run()
