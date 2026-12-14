from datetime import datetime
import streamlit as st
from components import holiday

SEASONS = {
    "Winter (Dec–Feb)": (66, 50, 59, 2.0, "Cool evenings and passing rain make a warm layer useful after sunset.", ["Rain shell", "Warm sweater", "Closed shoes"]),
    "Spring (Mar–May)": (68, 56, 61, 0.8, "May Gray can linger until lunch. Save a beach walk for the afternoon.", ["Light jacket", "Long pants", "Walking shoes"]),
    "Summer (Jun–Aug)": (75, 66, 69, 0.1, "June Gloom brings cloudy mornings. Inland parks often feel much hotter than the coast.", ["Swimsuit", "Beach towel", "Light sweatshirt"]),
    "Fall (Sep–Nov)": (74, 60, 66, 0.5, "September often has warm beach days. Pack layers for earlier sunsets in November.", ["Swimsuit", "Windbreaker", "Evening layers"]),
}


def render():
    holiday.render()
    st.header("Seasonal weather & packing")
    season = st.selectbox("Travel season", list(SEASONS), index=datetime.now().month % 12 // 3)
    high, low, water, rain, tip, items = SEASONS[season]
    for col, label, value in zip(st.columns(4), ["Average high", "Average low", "Ocean", "Rain / month"],
                                 [f"{high}°F", f"{low}°F", f"{water}°F", f"{rain:.1f} in"]):
        col.metric(label, value, border=True)
    st.caption("Approximate coastal seasonal averages. Check the [local forecast](https://www.weather.gov/sgx/) before leaving.")
    st.info(tip)
    st.subheader("Packing checklist")
    for item in ["Sunscreen", "Refillable bottle", "Sun hat"] + items:
        st.checkbox(item, key="pack_" + item)

