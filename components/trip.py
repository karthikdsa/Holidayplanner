import streamlit as st
from utils.data_processing import PLAY, maps


def add(name, note, location=None):
    plan = st.session_state.plan
    saved = name in plan
    if st.button("Added to trip" if saved else "Add to Itinerary", key="add_" + name,
                 icon=":material/check:" if saved else ":material/add:", disabled=saved):
        plan[name] = (st.session_state.target, note, maps(location or name))
        st.rerun()


def render(days, traveler, diet):
    st.header("My Custom Trip")
    plan = st.session_state.plan
    if not plan:
        st.info("Choose a day in the sidebar, then add an attraction, restaurant or play area.")
    else:
        export = ["# San Diego", f"{days} days | {traveler} | {diet}"]
        overflow = any(v[0] > days for v in plan.values())
        if overflow:
            st.warning("Your shorter trip has stops outside its dates. Move or remove them to download.")
        for day in sorted({v[0] for v in plan.values()}):
            st.subheader(f"Day {day}")
            export.append(f"\n## Day {day}")
            for name, (assigned, note, url) in list(plan.items()):
                if day != assigned:
                    continue
                info, move, remove = st.columns([5, 2, 1], vertical_alignment="center")
                info.markdown(f"**[{name}]({url})**  \n{note}")
                dest = move.selectbox("Move " + name, sorted(set(range(1, days + 1)) | {day}),
                                      index=min(day-1, days), format_func=lambda n: f"Day {n}",
                                      key=f"move_{name}_{day}_{days}", label_visibility="collapsed")
                if dest != day:
                    plan[name] = (dest, note, url)
                    st.rerun()
                if remove.button("✕", key="remove_" + name, help="Remove " + name):
                    del plan[name]
                    st.rerun()
                export.append(f"- [{name}]({url}) — {note}")
        st.download_button("Download trip (.md)", "\n".join(export), "san-diego.md",
                           "text/markdown", disabled=overflow, type="primary")
    st.divider()
    st.header("Playgrounds & splash spots")
    for name, note in PLAY.items():
        with st.container(border=True):
            st.markdown(f"**[{name}]({maps(name)})**")
            st.write(note)
            add(name, note)
    st.header("Local Know-How")
    st.markdown("""
**Where to stay** · Mission Valley / Hotel Circle works well for drivers and family budgets.
Pick La Jolla for coastal walks, the Gaslamp Quarter for nightlife and Coronado for quiet beach mornings.

**Getting around** · Take the San Diego Trolley between Old Town, downtown and Little Italy.
A car helps for Safari Park and beach hopping. Leave extra time on I-5 during weekday
commutes, especially around 7–9 am and 3–6 pm.

**Free afternoons** · Start with the gardens at Balboa Park, watch boats along the Embarcadero
or catch sunset at Coronado Central Beach. Parking and transport can cost extra.
""")

