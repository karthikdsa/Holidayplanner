from base64 import b64encode
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from typing import NamedTuple

import requests
import streamlit as st
from PIL import Image

from components.trip import add
from utils.data_processing import maps


class Beach(NamedTuple):
    name: str
    pin: str
    file: str
    credit: str
    rating: int
    highlight: str
    light: str
    parking: str

    @property
    def url(self):
        return "https://upload.wikimedia.org/wikipedia/commons/" + self.file


BAY = "Stephen Bay, [stephenbayphotography.com](https://stephenbayphotography.com) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)"
SHARE = "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)"
BEACHES = [
    Beach("La Jolla Cove & Children's Pool", "La Jolla Cove",
          "2/29/La_Jolla_Cove,_San_Diego.jpg", BAY, 4,
          "Follow the bluff walk for sea lions at the Cove and harbor seals near Children's Pool. Observe from the promenade and respect seasonal closures.",
          "Early morning for wildlife portraits or 45 minutes before sunset for warm cliffs.",
          "Try timed spaces along Coast Boulevard early or use a village garage."),
    Beach("Coronado Beach & Hotel del Coronado", "Coronado Central Beach",
          "f/f0/View_of_hotel_from_the_beach,_Hotel_del_Coronado,_Coronado,_CA.jpg",
          "KMPhotoLA1 · " + SHARE, 5,
          "Wide, flat sand sparkles gold in low light. Frame the hotel's red roofs from the beach, then visit Ferry Landing for the downtown skyline.",
          "An hour before sunset for sparkling sand. Blue hour for the skyline.",
          "Look along Ocean Boulevard or budget for a paid hotel lot."),
    Beach("Sunset Cliffs Natural Park", "Sunset Cliffs Natural Park",
          "d/d4/Sunset_Cliffs_in_San_Diego,_California.jpg", "Redideo · " + SHARE, 2,
          "Waves trace the base of dramatic ocean bluffs. Choose signed overlooks and keep children well back from exposed edges.",
          "Arrive 45 minutes before sunset for silhouettes and changing sky colors.",
          "Try the small lots along Sunset Cliffs Boulevard. Leave time to walk."),
    Beach("La Jolla Shores & Scripps Pier", "Kellogg Park",
          "2/21/Scripps_Pier_La_Jolla_California.jpg",
          "Bruce D. Lightner · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)", 5,
          "Often gentle waves and a playground at Kellogg Park make this an easy family stop. Photograph the research pier from the sand.",
          "Late afternoon for reflections between the pilings. Check tides first.",
          "Use the Kellogg Park lot off Camino del Oro before the midday crowds."),
    Beach("Torrey Pines State Natural Reserve", "Torrey Pines State Natural Reserve",
          "8/80/Overlooking_the_steep_Torrey_Sandstone_cliffs_of_Torrey_Pines_State_Natural_Resever_and_Black%27s_Beach_below.jpg",
          "Stch2022 · [CC0](https://creativecommons.org/publicdomain/zero/1.0/)", 3,
          "Coastal trails lead to broad ocean overlooks. Check trail closures after rain and plan a return before closing.",
          "Morning for clear trail photos or two hours before sunset for warm sandstone.",
          "Budget for state beach parking. Upper lots have limited capacity."),
]

ART = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400">
<rect width="800" height="400" fill="#94dcdf"/><circle cx="565" cy="150" r="85" fill="#ffdfa5"/>
<path d="M0 220H800V400H0Z" fill="#00a3bd"/><path d="M0 270Q300 200 800 300V400H0" fill="#0077b6"/>
<path d="M0 130L205 190L260 265L380 290L415 340L0 400" fill="#08536d"/>
<path d="M0 400Q300 310 800 370V400Z" fill="#f7d9ae"/></svg>"""


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "pexels"
LOGO = ASSETS.parent / "sundiego-sunset.png"
HERO = 20154999
COLLECTIONS = {
    "Beaches": [
        (10074194, "Surf along the sandstone", "Rachael Porter"),
        (19304146, "The pier at golden hour", "J. Mag"),
        (33046790, "A walk along the water", "Co Hai"),
    ],
    "Bay & skyline": [
        (34271111, "Sailboats on San Diego Bay", "Tapas S"),
        (18558647, "Marina lights", "Stephen Leonardi"),
        (7998687, "Downtown at blue hour", "Leon Liang"),
    ],
    "Coastal details": [
        (30493912, "Palms above the bluffs", "Allie Feeley"),
        (11052972, "Waves on the rocks", "Solvej Nielsen"),
        (33621657, "Homes by the sea", "thekameragrapher"),
    ],
}


def credit(photo_id, author):
    return f"[{author} ? Pexels](https://www.pexels.com/photo/{photo_id}/)"


@st.cache_data(show_spinner=False)
def hero_background():
    data = (ASSETS / f"{HERO}.jpg").read_bytes()
    return "data:image/jpeg;base64," + b64encode(data).decode("ascii")


@st.cache_data(show_spinner=False)
def brand_icon():
    return "data:image/png;base64," + b64encode(LOGO.read_bytes()).decode("ascii")


def postcards():
    st.subheader("San Diego in photos")
    group = st.segmented_control("Photo collection", list(COLLECTIONS), default="Beaches",
                                 selection_mode="single", label_visibility="collapsed")
    for col, (photo_id, title, author) in zip(st.columns(3), COLLECTIONS[group or "Beaches"]):
        path = ASSETS / f"{photo_id}.jpg"
        with col:
            st.image(str(path) if path.is_file() else ART, width="stretch")
            st.markdown(f"**{title}**")
            st.caption(credit(photo_id, author))
    st.caption("[Explore more San Diego photos on Pexels](https://www.pexels.com/search/san%20diego/)")


def banner(days, stops):
    try:
        background = hero_background()
    except OSError:
        background = f"https://images.pexels.com/photos/{HERO}/pexels-photo-{HERO}.jpeg?w=1920"
    st.markdown("""
    <style>
    .stApp {--sunset:linear-gradient(115deg,#ffda63,#ff9944 52%,#ff6079);
      background:linear-gradient(155deg,#fff0cb,#ffdbce 24%,#fff8f2 48%,#e5f6fb) fixed}
    .stMainBlockContainer {max-width:1500px;padding:3.8rem clamp(1rem,4vw,4rem) 4rem}
    .coast {position:relative;overflow:hidden;border-radius:24px;color:white;
      padding:clamp(26px,4vw,60px);box-shadow:0 15px 36px #053d591c;
      background:linear-gradient(100deg,#021e3af5,#063251ad 57%,transparent),
      linear-gradient(180deg,#ff667575,#ffb34152 46%,transparent 77%),
      url("PHOTO") center 54%/cover no-repeat,linear-gradient(125deg,#0077B6,#00B4D8)}
    .coast {container-type:inline-size}
    .coast .brand {display:flex;align-items:center;gap:2cqw;margin:12px 0}
    .coast .brand img {width:min(19%,132px);height:auto}
    .coast h1 {color:white;font:800 min(13cqw,88px)/1.15 Arial,sans-serif;
      letter-spacing:-.05em;padding:0;margin:0;white-space:nowrap}
    .coast .sun {background:var(--sunset);background-clip:text;
      -webkit-background-clip:text;color:transparent}
    .coast .ai {color:#80e2ff}
    .coast small {color:#ffdf9e;font-weight:700;letter-spacing:.14em}
    @container (max-width:420px) {
      .coast .brand {flex-direction:column;gap:6px}
      .coast .brand img {width:86px}
      .coast h1 {font-size:16cqw}
      .coast small {font-size:10px}
    }
    @media (max-width:740px) {.coast {text-align:center}}
    .coast .tag {max-width:530px;font-size:clamp(17px,1.65vw,23px);line-height:1.4;
      text-shadow:0 1px 6px #052840}
    .coast .glass {display:inline-block;margin-top:26px;border:1px solid #ffffff73;
      background:#ffffff24;backdrop-filter:blur(15px);padding:8px 18px;border-radius:50px}
    .stMain [data-testid="stVerticalBlockBorderWrapper"] > div:first-child,
    .stMain [data-testid="stExpander"] details,.stMain [data-testid="stMetric"],
    .stMain [data-testid="stVerticalBlock"][class*="st-key-card_"] {
      border:1px solid #0077b628;border-radius:18px;background:#ffffffc9;
      backdrop-filter:blur(12px);box-shadow:0 7px 24px #0754750c}
    .stMain [data-testid="stMetric"] {padding:14px}
    [data-testid="stMetricValue"] {color:#006397}
    .stMain [data-testid="stImage"] img {border-radius:14px;aspect-ratio:16/9;object-fit:cover}
    .stTabs [data-baseweb="tab-list"] {gap:1.25rem}
    .stTabs [aria-selected="true"] p {font-weight:700;color:#0077B6}
    .stTabs [data-baseweb="tab-highlight"] {background:var(--sunset);height:3px}
    </style>
    """.replace("PHOTO", background), unsafe_allow_html=True)
    st.markdown(f"""
    <div class="coast">
      <small>SAN DIEGO &nbsp; / &nbsp; CALIFORNIA</small>
      <div class="brand">
        <img src="{brand_icon()}" alt="">
        <h1><span class="sun">Sun</span>Diego <span class="ai">AI</span></h1>
      </div>
      <div class="tag">Your AI Concierge for Beaches, Family Adventures &amp; Global Eats.</div>
      <div class="glass">{days} day{'s' if days != 1 else ''} &nbsp; · &nbsp;
      {stops} saved stop{'s' if stops != 1 else ''}</div>
    </div>
    """, unsafe_allow_html=True)
    st.caption(f"[La Jolla Cove]({BEACHES[0].url}) · {BAY} · Cropped with gradient overlay")


def photo(beach):
    root, name = beach.url.rsplit("/", 1)
    thumb = root.replace("/commons/", "/commons/thumb/") + f"/{name}/1280px-{name}"
    for url in (thumb, beach.url):
        try:
            response = requests.get(url, timeout=(3, 6), headers={"User-Agent": "SunDiegoAI/1.0 (Streamlit coastal guide)"})
            response.raise_for_status()
            with Image.open(BytesIO(response.content), formats=["JPEG"]) as img:
                img.draft("RGB", (640, 360))
                img.load()
            return response.content
        except (requests.RequestException, OSError, ValueError, Image.DecompressionBombError):
            continue
    return None


@st.cache_data(ttl=900, show_spinner="Loading coastal views…")
def gallery_photos():
    with ThreadPoolExecutor(max_workers=5) as pool:
        return list(pool.map(photo, BEACHES))


def render():
    postcards()
    st.header("Scenic Beaches & Sunset Spots")
    st.caption("Family ratings reflect access, play space and terrain. Photo windows are relative to local sunset.")
    columns = st.columns(2)
    for i, (beach, image) in enumerate(zip(BEACHES, gallery_photos())):
        with columns[i % 2].container(border=True, key=f"card_beach{i}"):
            st.image(image or ART, width="stretch")
            source = "Photo" if image else "Illustration · Open original photo"
            st.caption(f"[{source}]({beach.url}) · {beach.credit}")
            st.subheader(beach.name)
            st.markdown(f"**Kid-friendly · {beach.rating}/5** &nbsp; {'★' * beach.rating}{'☆' * (5-beach.rating)}")
            st.write(beach.highlight)
            st.markdown(f"**Photo window** · {beach.light}  \n**Parking** · {beach.parking}")
            st.markdown(f"[Directions]({maps(beach.pin)})")
            add(beach.name, beach.light + " " + beach.parking, beach.pin)
