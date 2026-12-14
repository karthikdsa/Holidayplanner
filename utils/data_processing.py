from typing import NamedTuple
from urllib.parse import quote_plus


class Attraction(NamedTuple):
    name: str
    adult: float
    child: float
    highlight: str
    time: str
    parking: str
    url: str


SIGHTS = {
    "zoo": Attraction("San Diego Zoo", 78, 68, "Pandas, the guided bus and leafy canyon trails in Balboa Park.", "At opening · allow 5–7 hours", "Check Zoo lot rates before arrival or take bus 7 to the park.", "https://zoo.sandiegozoo.org/tickets"),
    "safari": Attraction("San Diego Zoo Safari Park", 78, 68, "Ride the Africa Tram past herds in wide open habitats near Escondido.", "Early morning · allow a full day", "Budget for the paid lot and a longer inland drive.", "https://sdzsafaripark.org/tickets"),
    "sea": Attraction("SeaWorld San Diego", 90, 90, "Marine exhibits, family rides and coasters at Mission Bay.", "Weekday opening · full day", "Compare prepaid parking with gate prices. Admission varies by date.", "https://seaworld.com/san-diego/tickets/"),
    "midway": Attraction("USS Midway Museum", 39, 29, "Explore a retired aircraft carrier from the hangar to the flight deck.", "At opening · 3–4 hours", "Navy Pier has limited paid spaces. Walk from Santa Fe Depot.", "https://www.midway.org/visit/know-before-you-go"),
    "gardens": Attraction("Balboa Park · Free gardens", 0, 0, "Walk the Rose Garden, Desert Garden and Lily Pond. Some other gardens charge admission.", "Morning light · 1–2 hours", "Check lot signs for fees and use the park tram.", "https://balboapark.org/"),
    "pass": Attraction("Balboa Park · Explorer Limited Pass", 66, 43, "Pick four participating museums for one day. Zoo admission is separate.", "Start at museum opening · full day", "Park once and walk El Prado. Check museum closure days.", "https://explorer.balboapark.org/buypasses/explore/"),
    "cove": Attraction("La Jolla Cove", 0, 0, "Look for sea lions from the bluff and picnic at Ellen Browning Scripps Park.", "Before 9 am · 1–2 hours", "Look for timed street spaces or use a paid village garage.", "https://www.sandiego.gov/lifeguards/beaches/cove"),
    "birch": Attraction("Birch Aquarium at Scripps", 34.95, 29.95, "Kelp forest windows, seahorses and Pacific views above La Jolla Shores.", "First timed entry · 2 hours", "Use the visitor lot and check posted time limits.", "https://tickets.aquarium.ucsd.edu/mainstore"),
    "old": Attraction("Old Town San Diego", 0, 0, "Explore the state historic park plaza and adobe buildings. Tours may cost extra.", "Late morning · 2 hours", "Take the Blue or Green Line to Old Town or try the state park lots.", "https://www.parks.ca.gov/?page_id=663"),
    "cor": Attraction("Coronado Island", 0, 0, "Walk Orange Avenue and the broad sands of Central Beach.", "Late afternoon through sunset", "Try Ocean Boulevard early. The paid ferry lands across town from the beach.", "https://coronadovisitorcenter.com/"),
}


class Restaurant(NamedTuple):
    name: str
    cuisine: str
    area: str
    cost: str
    dish: str
    kids: bool = False
    veg: bool = False
    view: bool = False


FOOD = [
    Restaurant("Café Coyote", "Mexican & Baja", "Old Town", "$$", "Handmade tortillas and enchiladas", True, True),
    Restaurant("Fish Guts", "Mexican & Baja", "Barrio Logan", "$", "Baja fish tacos", True),
    Restaurant("The Taco Stand", "Mexican & Baja", "La Jolla", "$", "Nopal tacos and burritos", True, True),
    Restaurant("Dosa Studio", "Indian & South Asian", "Mira Mesa", "$", "Uttapam and sambar", True, True),
    Restaurant("Madras Cafe", "Indian & South Asian", "Sorrento Valley", "$", "Masala dosa and chutneys", True, True),
    Restaurant("Filippi’s Pizza Grotto", "Italian", "Little Italy", "$$", "Thick-crust pizza to share", True, True),
    Restaurant("Bencotto", "Italian", "Little Italy", "$$$", "House-made pasta", False, True),
    Restaurant("Shan Xi Magic Kitchen", "Chinese", "Convoy District", "$$", "Hand-pulled noodles", True),
    Restaurant("Tajima Convoy", "Japanese", "Convoy District", "$$", "Ramen and gyoza", True, True),
    Restaurant("Dae Jang Keum", "Korean", "Convoy District", "$$", "Tabletop barbecue", True),
    Restaurant("Phở Duyên Mai", "Vietnamese", "Convoy District", "$", "Phở and spring rolls", True),
    Restaurant("Koon Thai Kitchen", "Thai", "Convoy District", "$$", "Curries and basil stir-fry", True, True),
    Restaurant("Ali Baba Family Restaurant", "Middle Eastern", "El Cajon", "$$", "Iraqi bread and shared platters", True, True),
    Restaurant("Luna Grill Hillcrest", "Mediterranean", "Hillcrest", "$$", "Falafel bowls", False, True),
    Restaurant("Mitch’s Seafood", "Seafood", "Point Loma", "$$", "Fish tacos by the fishing boats", True, False, True),
    Restaurant("The Fish Market", "Seafood", "Downtown", "$$$", "Grilled catch on the bay", True, False, True),
    Restaurant("Malibu Farm", "Coastal American", "Seaport Village", "$$", "Farm-to-table lunch by the bay", True, False, True),
    Restaurant("George’s at the Cove", "Coastal American", "La Jolla", "$$$", "Ocean Terrace lunch above the cove", False, True, True),
]

PLAY = {
    "Waterfront Park": "Downtown · Climbing structures and splash fountains when operating. Pack a change of clothes and check fountain hours.",
    "Pepper Grove Playground": "Balboa Park · Pair a picnic and slides with the nearby museums. Follow paved paths with a stroller.",
    "Tecolote Shores": "Mission Bay · Play equipment, lawns and a long paved bayside stroller route.",
    "Kellogg Park": "La Jolla Shores · Beachside playground and a paved promenade. Arrive early for the lot.",
    "Belmont Park": "Mission Beach · Stroll the boardwalk and watch the wooden coaster. Entry is free, rides cost extra.",
}


def maps(name):
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(name + ", San Diego County, CA")


def dining(diet):
    return [r for r in FOOD if diet == "All" or (r.veg if diet == "Vegetarian/Vegan" else r.kids)]


def estimates(selected, adults, children, sea=90):
    def group(a, c):
        return round(adults * a + children * c, 2)

    costs = {k: group(sea, sea) if k == "sea" else group(SIGHTS[k].adult, SIGHTS[k].child)
             for k in selected}
    total = round(sum(costs.values()), 2)
    options = {"Individual tickets": total}
    if {"zoo", "safari"} <= costs.keys():
        options["Zoo 2-Visit + extras"] = round(total - costs["zoo"] - costs["safari"] + group(130, 120), 2)
    if "sea" in costs:
        wildlife = max(costs.get("zoo", 0), costs.get("safari", 0))
        options["CityPASS + extras"] = round(total - costs["sea"] - wildlife
            - costs.get("midway", 0) - costs.get("birch", 0) + group(171, 151), 2)
    return options

