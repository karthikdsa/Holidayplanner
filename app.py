import streamlit as st

from components import attractions, chat, coast, dining, trip, weather

st.set_page_config(page_title="SunDiego AI | San Diego Travel Planner",
                   page_icon=str(coast.LOGO), layout="wide")
st.session_state.setdefault("plan", {})

with st.sidebar:
    st.header("Trip settings")
    traveler = st.selectbox("Traveler Type", [
        "First-Timers", "Families with Kids", "Couples", "Solo/Budget"
    ])
    duration = st.radio("Trip Duration", ["1-Day", "3-Day", "5-Day"],
                        index=1, horizontal=True)
    days = int(duration[0])
    diet = st.selectbox("Dietary Preference", [
        "All", "Vegetarian/Vegan", "Kid-Friendly"
    ])
    if st.session_state.get("target", 1) > days:
        st.session_state.target = 1
    st.selectbox("Add new stops to", range(1, days + 1),
                 format_func=lambda n: f"Day {n}", key="target")
    st.divider()
    chat.render(traveler, days, diet)

coast.banner(days, len(st.session_state.plan))
sights, beaches, climate, food, planner = st.tabs([
    "Attractions & tickets", "Scenic Beaches & Sunset Spots", "Weather & packing",
    "Food Around the World", "Play & my trip"
], key="section", on_change="rerun")
with sights:
    attractions.render(traveler)
if beaches.open:
    with beaches:
        coast.render()
with climate:
    weather.render()
with food:
    dining.render(diet)
with planner:
    trip.render(days, traveler, diet)
