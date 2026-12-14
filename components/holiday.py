from datetime import date

import pandas as pd
import streamlit as st

from utils.holiday import DAYS, fetch

forecast = st.cache_data(ttl=900, show_spinner="Checking San Diego weather…")(fetch)

PHASES = [
    ("Dec 14–20", "Mid-December Sunny Stretch", "70–73°F highs", "Dry, sunny afternoons for La Jolla Shores. Bring a light jacket for sunset."),
    ("Dec 21–27", "Christmas Week Cool-Down", "63–64°F highs · 46–50°F lows", "30–35% chance of light rain Dec 24–25 in this scenario. Keep an indoor option handy."),
    ("Dec 28 – Jan 3", "New Year's Week Outlook", "61–66°F highs", "Mild afternoons and crisp evenings. Add a warm layer before a waterfront walk."),
]


def render():
    st.header("Holiday Season Forecast & Outlook (Through Jan 3)")
    st.caption("Dec 14, 2026 – Jan 3, 2027 · San Diego, CA · Pacific time")
    enabled = st.toggle("Use live Open-Meteo weather", key="live_weather")
    current, live = forecast() if enabled else (None, {})
    if enabled:
        if current:
            stamp, temp, precip = current
            st.info(f"Downtown San Diego · {temp:.1f}°F · {precip:.2f} in precipitation · {stamp} PT")
        else:
            st.warning("Current conditions are unavailable.")
        if live:
            first, last = min(live), max(live)
            st.caption(f"Forecast for {len(live)} of 21 dates between {first:%b %d} and {last:%b %d}. Other days use the built-in outlook. Select a day to check its source.")
        else:
            st.info("No live forecast dates available for this window. Showing the built-in outlook.")
        st.caption("Weather data by [Open-Meteo](https://open-meteo.com/) · Cached for 15 minutes.")
    st.subheader("Three-week planning outlook")
    st.caption("These three summaries are illustrative, including the Christmas rain chances. Live data updates the chart and daily details only.")
    for i, (col, (dates, title, temperatures, summary)) in enumerate(zip(st.columns(3), PHASES)):
        with col.container(border=True, key=f"card_phase{i}"):
            st.caption(dates.upper())
            st.markdown(f"**{title}**")
            st.markdown(f":blue[{temperatures}]")
            st.write(summary)
    rows = DAYS | live
    table = pd.DataFrame([{"Date": pd.Timestamp(day), "Daytime high": hi, "Nighttime low": lo}
                          for day, (hi, lo, _) in rows.items()])
    st.line_chart(table, x="Date", y=["Daytime high", "Nighttime low"],
                  y_label="Temperature (°F)", color=["#DB672D", "#0077B6"], height=290)
    st.caption("Built-in daily values illustrate the three ranges. Hover for temperatures or select a date for details.")
    day = st.select_slider("Explore a holiday date", options=list(rows), value=date(2026, 12, 24),
                           format_func=lambda d: d.strftime("%b %d"), key="holiday_day")
    high, low, chance = rows[day]
    source = "Open-Meteo forecast" if day in live else "Built-in planning scenario"
    st.markdown(f"**{day:%A, %B %d}** · {source}")
    a, b, c = st.columns(3)
    a.metric("Daytime high", f"{high:g}°F")
    b.metric("Nighttime low", f"{low:g}°F")
    c.metric("Precipitation chance", "—" if chance is None else f"{chance:g}%")
    if chance is not None and chance >= 30:
        st.info("**Rainy Day Indoor Backup** · Try Birch Aquarium’s kelp forest or a Balboa Park museum. Verify holiday hours first, especially on Christmas Day. Keep a hotel game or movie afternoon as a fallback.")
    with st.expander("New Year's Week · Layered clothing checklist", expanded=day >= date(2026, 12, 28)):
        for item in ["Breathable base layer", "Warm fleece or sweater", "Windproof rain shell", "Long pants and closed shoes"]:
            st.checkbox(item, key="nye_" + item)
    st.divider()
