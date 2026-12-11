import os
from datetime import date, datetime
from pathlib import Path

import folium
import pandas as pd
import requests
import streamlit as st
from streamlit_folium import st_folium

API_URL = os.getenv("API_URL", "http://localhost:8000")
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SQUIRREL_IMAGE = DATA_DIR / "squirrel.jpeg"
IMAGE_CHILL = DATA_DIR / "squirrel-chill.jpeg"
IMAGE_RUNNING = DATA_DIR / "squirrel-running-from.jpeg"

# Centre de Central Park (lat, lon)
MAP_CENTER = [40.7829, -73.9654]
DEFAULT_X = -73.9654  # longitude
DEFAULT_Y = 40.7829  # latitude
DATE_MIN = date(2018, 10, 6)
DATE_MAX = date(2018, 10, 20)

SHIFT_OPTIONS = {"Matin": 0, "Après-midi": 1}
AGE_OPTIONS = {"Adulte": 0, "Jeune": 1}
FUR_COLOR_OPTIONS = {"Noir": 0, "Cannelle": 1, "Gris": 2}
LOCATION_OPTIONS = {"En hauteur": 0, "Au sol": 1}

SHIFT_LABELS = {v: k for k, v in SHIFT_OPTIONS.items()}
AGE_LABELS = {v: k for k, v in AGE_OPTIONS.items()}
FUR_LABELS = {v: k for k, v in FUR_COLOR_OPTIONS.items()}
LOCATION_LABELS = {v: k for k, v in LOCATION_OPTIONS.items()}
BOOL_LABELS = {0: "Non", 1: "Oui"}
RUNS_FROM_LABELS = {0: "Ne fuit pas", 1: "Fuit"}

def to_model_date(d: date) -> int:
    """Convertit une date en format MMDDYYYY attendu par le modèle."""
    return int(f"{d.month:02d}{d.day:02d}{d.year}")


def format_model_date(value) -> str:
    try:
        parsed = datetime.strptime(str(int(value)), "%m%d%Y")
        return parsed.strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return str(value)


def decode_squirrel(squirrel: dict) -> dict:
    return {
        "ID": str(squirrel.get("_id", ""))[:8],
        "Date": format_model_date(squirrel.get("Date")),
        "Période": SHIFT_LABELS.get(squirrel.get("Shift"), squirrel.get("Shift")),
        "Âge": AGE_LABELS.get(squirrel.get("Age"), squirrel.get("Age")),
        "Pelage": FUR_LABELS.get(
            squirrel.get("Primary Fur Color"), squirrel.get("Primary Fur Color")
        ),
        "Emplacement": LOCATION_LABELS.get(
            squirrel.get("Location"), squirrel.get("Location")
        ),
        "X (lon)": round(float(squirrel["X"]), 5) if squirrel.get("X") is not None else None,
        "Y (lat)": round(float(squirrel["Y"]), 5) if squirrel.get("Y") is not None else None,
        "Court": BOOL_LABELS.get(squirrel.get("Running"), squirrel.get("Running")),
        "Poursuit": BOOL_LABELS.get(squirrel.get("Chasing"), squirrel.get("Chasing")),
        "Grimpe": BOOL_LABELS.get(squirrel.get("Climbing"), squirrel.get("Climbing")),
        "Mange": BOOL_LABELS.get(squirrel.get("Eating"), squirrel.get("Eating")),
        "Fouille": BOOL_LABELS.get(squirrel.get("Foraging"), squirrel.get("Foraging")),
        "Kuks": BOOL_LABELS.get(squirrel.get("Kuks"), squirrel.get("Kuks")),
        "Quaas": BOOL_LABELS.get(squirrel.get("Quaas"), squirrel.get("Quaas")),
        "Queue dressée": BOOL_LABELS.get(
            squirrel.get("Tail flags"), squirrel.get("Tail flags")
        ),
        "Queue frétille": BOOL_LABELS.get(
            squirrel.get("Tail twitches"), squirrel.get("Tail twitches")
        ),
        "Fuite": RUNS_FROM_LABELS.get(
            squirrel.get("runs_from"), squirrel.get("runs_from")
        ),
    }


def render_squirrels_table(squirrels: list[dict]) -> None:
    if not squirrels:
        st.info("Aucun écureuil enregistré pour le moment.")
        return

    df = pd.DataFrame([decode_squirrel(s) for s in squirrels])
    fleeing = sum(1 for s in squirrels if s.get("runs_from") == 1)
    calm = len(squirrels) - fleeing

    m1, m2, m3 = st.columns(3)
    m1.metric("Total", len(squirrels))
    m2.metric("En fuite", fleeing)
    m3.metric("Tranquilles", calm)

    st.dataframe(df, use_container_width=True, hide_index=True)

    with st.expander("JSON brut"):
        st.json(squirrels)


st.set_page_config(page_title="L'écureuil fuit-il ?", page_icon="🐿️")
st.title("Prédiction : l'écureuil que vous avez vu dans Central Park fuit-il ?")
st.caption("Renseigne les caractéristiques du modèle puis envoie la requête au serveur.")
st.image(str(SQUIRREL_IMAGE), use_container_width=True)

if "coord_x" not in st.session_state:
    st.session_state.coord_x = DEFAULT_X
if "coord_y" not in st.session_state:
    st.session_state.coord_y = DEFAULT_Y

st.subheader("Localisation")
st.caption("Clique sur la carte pour choisir les coordonnées (X = longitude, Y = latitude).")

m = folium.Map(location=MAP_CENTER, zoom_start=14)
folium.Marker(
    [st.session_state.coord_y, st.session_state.coord_x],
    tooltip="Point sélectionné",
    popup=f"X={st.session_state.coord_x:.5f}, Y={st.session_state.coord_y:.5f}",
).add_to(m)

map_data = st_folium(
    m,
    width=700,
    height=400,
    returned_objects=["last_clicked"],
    key="central_park_map",
)

if map_data and map_data.get("last_clicked"):
    clicked = map_data["last_clicked"]
    st.session_state.coord_x = float(clicked["lng"])
    st.session_state.coord_y = float(clicked["lat"])

col_x, col_y = st.columns(2)
with col_x:
    st.metric("X (longitude)", f"{st.session_state.coord_x:.6f}")
with col_y:
    st.metric("Y (latitude)", f"{st.session_state.coord_y:.6f}")

with st.form("squirrel_form"):
    st.subheader("Contexte")
    shift_label = st.radio("Période", options=list(SHIFT_OPTIONS.keys()), horizontal=True)
    observation_date = st.date_input(
        "Date d'observation",
        value=date(2018, 10, 12),
        min_value=DATE_MIN,
        max_value=DATE_MAX,
        format="DD/MM/YYYY",
    )
    age_label = st.radio("Âge", options=list(AGE_OPTIONS.keys()), horizontal=True)
    fur_label = st.selectbox(
        "Couleur principale du pelage",
        options=list(FUR_COLOR_OPTIONS.keys()),
        index=list(FUR_COLOR_OPTIONS.keys()).index("Gris"),
    )
    location_label = st.radio(
        "Emplacement", options=list(LOCATION_OPTIONS.keys()), horizontal=True
    )

    st.subheader("Activités observées")
    act_col1, act_col2 = st.columns(2)
    with act_col1:
        running = st.checkbox("Court")
        chasing = st.checkbox("Poursuit")
        climbing = st.checkbox("Grimpe")
    with act_col2:
        eating = st.checkbox("Mange")
        foraging = st.checkbox("Fouille / cherche de la nourriture")

    st.subheader("Signaux")
    sig_col1, sig_col2 = st.columns(2)
    with sig_col1:
        kuks = st.checkbox("Cri « kuks »")
        quaas = st.checkbox("Cri « quaas »")
    with sig_col2:
        tail_flags = st.checkbox("Queue dressée")
        tail_twitches = st.checkbox("Queue qui frétille")

    submitted = st.form_submit_button("Prédire la fuite")

if submitted:
    payload = {
        "X": st.session_state.coord_x,
        "Y": st.session_state.coord_y,
        "Shift": SHIFT_OPTIONS[shift_label],
        "Date": to_model_date(observation_date),
        "Age": AGE_OPTIONS[age_label],
        "Primary Fur Color": FUR_COLOR_OPTIONS[fur_label],
        "Location": LOCATION_OPTIONS[location_label],
        "Running": int(running),
        "Chasing": int(chasing),
        "Climbing": int(climbing),
        "Eating": int(eating),
        "Foraging": int(foraging),
        "Kuks": int(kuks),
        "Quaas": int(quaas),
        "Tail flags": int(tail_flags),
        "Tail twitches": int(tail_twitches),
    }

    with st.expander("Payload envoyé"):
        st.json(payload)

    try:
        response = requests.post(f"{API_URL}/new_squirrel", json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        runs_from = result.get("squirrel", {}).get("runs_from")
        st.session_state.last_prediction = runs_from
        st.session_state.last_result = result
    except requests.RequestException as exc:
        st.session_state.last_prediction = None
        st.error(f"Erreur lors de l'appel API : {exc}")

if st.session_state.get("last_prediction") is not None:
    st.divider()
    st.subheader("Résultat de la prédiction")
    if st.session_state.last_prediction == 1:
        st.error("L'écureuil **fuit** (`runs_from = 1`)")
        st.image(str(IMAGE_RUNNING), caption="Écureuil en fuite", use_container_width=True)
    else:
        st.success("L'écureuil **ne fuit pas** (`runs_from = 0`)")
        st.image(str(IMAGE_CHILL), caption="Écureuil tranquille", use_container_width=True)

    last_squirrel = (st.session_state.get("last_result") or {}).get("squirrel")
    if last_squirrel:
        st.markdown("#### Détail de l'observation")
        render_squirrels_table([last_squirrel])

st.divider()
st.subheader("Écureuils enregistrés")
if st.button("Charger la liste", type="primary"):
    try:
        response = requests.get(f"{API_URL}/squirrels", timeout=10)
        response.raise_for_status()
        st.session_state.squirrels = response.json().get("squirrels", [])
    except requests.RequestException as exc:
        st.error(f"Erreur lors de l'appel API : {exc}")

if "squirrels" in st.session_state:
    render_squirrels_table(st.session_state.squirrels)
