import streamlit as st
from components.trip import add
from utils.data_processing import SIGHTS, estimates


def render(traveler):
    st.header("Ticket Budget Estimator")
    with st.container(border=True):
        a, b, c = st.columns(3)
        adults = a.number_input("Adults", 0, value=1 if traveler == "Solo/Budget" else 2, key="adults")
        children = b.number_input("Children", 0, value=int(traveler == "Families with Kids"), key="children")
        sea = c.number_input("SeaWorld · USD per guest", 0.0, value=90.0)
        st.caption("Select paid stops to compare the same itinerary across passes. Free stops are listed below.")
        grid = st.columns(3)
        selected = [k for i, (k, s) in enumerate(SIGHTS.items()) if s.adult and
                    grid[i % 3].checkbox(s.name, key="ticket_" + k)]
        options = estimates(selected, adults, children, sea)
        base = options["Individual tickets"]
        if adults + children == 0:
            st.warning("Add at least one traveler.")
        for col, (label, amount) in zip(st.columns(len(options)), options.items()):
            delta = round(amount - base, 2)
            col.metric(label, f"${amount:,.2f}", f"{delta:+,.2f} USD" if delta else None, delta_color="inverse")
        if not selected or len(options) == 1:
            st.caption("Choose both wildlife parks or include SeaWorld to see a bundle comparison.")
        elif min(options.values()) < base:
            st.success(f"Estimated savings with {min(options, key=options.get)} · ${base - min(options.values()):,.2f}")
        st.caption("[Zoo 2-Visit](https://zoo.sandiegozoo.org/tickets) covers both wildlife parks. "
                   "[SeaWorld CityPASS](https://www.citypass.com/san-diego) includes a $2 per-person fee here "
                   "and covers SeaWorld plus Midway, Birch and one wildlife park. Extra stops are priced separately.")
        st.caption("USD estimates for ages 13+ and 4–11. Check other ages, taxes, parking, date restrictions and live prices on official sites. SeaWorld uses an editable example rate.")
    st.header("Explore San Diego")
    priority = {"Families with Kids": "zoo", "Couples": "cor", "Solo/Budget": "gardens", "First-Timers": "cove"}[traveler]
    for key in sorted(SIGHTS, key=lambda k: k != priority):
        s = SIGHTS[key]
        adult, child = (sea, sea) if key == "sea" else (s.adult, s.child)
        price = f"Adult ${adult:g} · Child ${child:g}" if adult else "Free entry"
        with st.expander(f"{s.name}  ·  {price}".replace("$", "\\$"), expanded=key == priority):
            st.write(s.highlight)
            st.markdown(f"**Best time** · {s.time}  \n**Parking** · {s.parking}")
            st.markdown(f"[Official visitor information]({s.url})")
            add(s.name, s.time + ". " + s.parking, "Balboa Park" if key in ("gardens", "pass") else s.name)
