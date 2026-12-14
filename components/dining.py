import streamlit as st
from components.trip import add
from utils.data_processing import FOOD, dining, maps


def render(diet):
    st.header("Food Around the World")
    query = st.text_input("Search restaurants, dishes or neighborhoods", placeholder="Try tacos, ramen or Little Italy")
    a, b, c = st.columns(3)
    cuisines = a.multiselect("Cuisine country / region", sorted({r.cuisine for r in FOOD}))
    areas = b.multiselect("Neighborhood", sorted({r.area for r in FOOD}))
    prices = c.multiselect("Budget tier", ["$", "$$", "$$$"])
    kids = a.checkbox("Kid-Friendly")
    veg = b.checkbox("Vegetarian-Friendly")
    view = c.checkbox("Waterfront Views")
    matches = [r for r in dining(diet) if
               query.strip().casefold() in " ".join(r[:5]).casefold()
               and (not cuisines or r.cuisine in cuisines)
               and (not areas or r.area in areas) and (not prices or r.cost in prices)
               and (not kids or r.kids) and (not veg or r.veg) and (not view or r.view)]
    st.caption(f"{len(matches)} places · Sidebar preference applies ({diet}). Confirm hours, views and vegan ingredients directly.")
    if not matches:
        st.info("Try clearing a filter or choosing All in the sidebar.")
    grid = st.columns(2)
    for i, r in enumerate(matches):
        location = r.name + ", " + r.area
        with grid[i % 2].container(border=True):
            st.subheader(r.name)
            st.caption(f"{r.cuisine}  ·  {r.area}  ·  {r.cost}")
            st.write(r.dish)
            tags = [label for active, label in [(r.kids, "Kids"), (r.veg, "Vegetarian"), (r.view, "Water views")] if active]
            st.markdown(f"[Directions]({maps(location)})  " + " · ".join(tags))
            add(r.name, f"{r.area} · {r.dish} ({r.cost})", location)
