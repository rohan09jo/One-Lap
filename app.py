import fastf1
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from onelap.core import compare, time_delta


@st.cache_resource(show_spinner="Loading session...")
def session(year, event, kind):
    s = fastf1.get_session(year, event, kind)
    s.load(weather=False, messages=False)
    return s


st.title("One Lap")
year = st.sidebar.number_input("Year", 2019, 2026, 2025)
event = st.sidebar.text_input("Grand Prix", "Monza")
kind = st.sidebar.selectbox("Session", ["Q", "R"])
na = st.sidebar.text_input("Driver A", "VER").upper()
nb = st.sidebar.text_input("Driver B", "NOR").upper()

try:
    s = session(year, event, kind)
    a, b = (s.laps.pick_drivers(n).pick_fastest().get_car_data().add_distance()
            for n in (na, nb))
except Exception as e:
    st.error(f"Couldn't load that lap. Check event and driver codes. ({e})")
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
