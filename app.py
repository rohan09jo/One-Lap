import time
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
from plotly.subplots import make_subplots

from onelap.core import compare, time_delta

API = "https://api.openf1.org/v1/"


@st.cache_data(show_spinner="Fetching from OpenF1...")
def get(query):
    time.sleep(0.4)  # free tier allows 3 requests per second
    r = requests.get(API + query, timeout=30)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError(f"no data for {query}")
    return data


def fastest_lap(session_key, code):
    drivers = get(f"drivers?session_key={session_key}")
    number = next((d["driver_number"] for d in drivers if d["name_acronym"] == code), None)
    if number is None:
        raise ValueError(f"no driver {code} in this session")
    who = f"session_key={session_key}&driver_number={number}"
    laps = [x for x in get(f"laps?{who}") if x["lap_duration"] and x["date_start"]]
    best = min(laps, key=lambda x: x["lap_duration"])
    start = pd.Timestamp(best["date_start"])
    end = start + pd.Timedelta(seconds=best["lap_duration"])
    car = pd.DataFrame(get(f"car_data?{who}&date>={quote(start.isoformat())}"
                           f"&date<={quote(end.isoformat())}"))
    t = pd.to_datetime(car.date, format="ISO8601") - start
    step = t.dt.total_seconds().diff().fillna(t.iloc[0].total_seconds())
    return pd.DataFrame(dict(
        Time=t, Distance=(car.speed / 3.6 * step).cumsum(), Speed=car.speed,
        Throttle=car.throttle, Brake=car.brake > 0, nGear=car.n_gear))


st.title("One Lap")
year = st.sidebar.number_input("Year", 2023, 2026, 2025)
circuit = st.sidebar.text_input("Circuit", "Monza")
kind = st.sidebar.selectbox("Session", ["Qualifying", "Race"])
na = st.sidebar.text_input("Driver A", "VER").upper()
nb = st.sidebar.text_input("Driver B", "NOR").upper()

try:
    key = get(f"sessions?year={year}&circuit_short_name={quote(circuit)}"
              f"&session_name={kind}")[0]["session_key"]
    a, b = fastest_lap(key, na), fastest_lap(key, nb)
except Exception as e:
    st.error(f"Couldn't load that lap. ({e})")
    st.stop()

rows = ["Speed", "Throttle", "Brake", "nGear"]
fig = make_subplots(rows=5, cols=1, shared_xaxes=True,
                    subplot_titles=rows + [f"Delta (s), + means {nb} behind"])
for r, col in enumerate(rows, 1):
    for lap, name, colour in ((a, na, "#1f77b4"), (b, nb, "#ff7f0e")):
        fig.add_scatter(x=lap.Distance, y=lap[col].astype(float), name=name,
                        line_color=colour, showlegend=r == 1, row=r, col=1)
x, y = time_delta(a, b)
fig.add_trace(go.Scatter(x=x, y=y, name="Delta", showlegend=False), row=5, col=1)
fig.update_layout(height=950, hovermode="x unified")
st.plotly_chart(fig)
st.subheader("Where the time goes")
for line in compare(a, b, na, nb):
    st.write(line)
