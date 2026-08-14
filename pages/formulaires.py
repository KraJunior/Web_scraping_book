import streamlit as st

st.set_page_config(page_title="Formulaires", page_icon="", layout="wide")
st.title("Formulaires")

st.markdown(
    """
Accède aux deux formulaires du projet. Toute la logique conditionnelle
(rôle "Autre", usages précédents, problèmes rencontrés, calcul de
satisfaction) est configurée directement sur chaque plateforme — cette
page ne fait que donner l'accès.
"""
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Kobo Toolbox")
    st.link_button("Ouvrir le formulaire Kobo", "https://ee.kobotoolbox.org/x/ow07ebXE")

with col2:
    st.subheader("Google Forms")
    st.link_button(
        "Ouvrir le formulaire Google Forms", "https://forms.gle/ut69QmzqnvyiYRucA"
    )
