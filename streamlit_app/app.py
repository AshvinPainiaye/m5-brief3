import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://api:8000")

st.set_page_config(page_title="FastIA Frontend", page_icon="📊")
st.title("FastIA - Demo frontend")
st.write("Cette interface envoie des données au backend FastAPI.")

color = st.selectbox("Choisir une couleur", ["Red", "Blue", "Green", "Yellow"])

if st.button("Envoyer"):
    try:
        response = requests.post(f"{API_URL}/data", data={"data": color}, timeout=5)
        response.raise_for_status()
        st.success(response.json()["message"])
    except requests.RequestException as exc:
        st.error(f"Erreur lors de l'appel API : {exc}")

if st.button("Tester /health"):
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        response.raise_for_status()
        st.json(response.json())
    except requests.RequestException as exc:
        st.error(f"API indisponible : {exc}")
