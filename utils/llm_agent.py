from openai import OpenAI
from utils.data_processing import SIGHTS, PLAY, dining


def local_answer(question, traveler, days, diet):
    q = question.casefold()

    def asks(*words):
        return any(w in q for w in words)

    if asks("rain", "indoor", "bad weather"):
        return "Try " + SIGHTS["birch"].name + " for indoor exhibits, or pick Balboa Park museums. Check opening days before buying the Explorer pass."
    if asks("zoo", "safari"):
        return ("Choose the Zoo for a shorter drive, shaded trails and a guided bus in town. "
                "Choose Safari Park for open habitats and the Africa Tram. Start early inland. "
                + ("With kids, I’d start at the Zoo." if traveler == "Families with Kids" else
                   "Give each its own day if visiting both."))
    if asks("free", "cheap", "budget"):
        return "Free entry · " + ", ".join(s.name for s in SIGHTS.values() if not s.adult) + ". Allow for transport and parking."
    if asks("food", "eat", "lunch", "dinner", "restaurant", "taco", "veg", "indian", "pizza"):
        places = [r for r in dining(diet) if not asks("veg") or r.veg]
        terms = {t.strip("?,.") for t in q.split() if len(t) >= 4}
        places.sort(key=lambda r: -sum(t in " ".join(r[:5]).casefold() for t in terms))
        return "\n".join(f"- **{r.name}** in {r.area} · {r.dish}" for r in places[:3]) + "\n\nConfirm vegan preparations with staff."
    if asks("play", "splash", "stroller"):
        return "\n".join(f"- **{name}** · {note}" for name, note in PLAY.items())
    if asks("itiner", "day", "plan", "must", "best", "visit"):
        routes = {
            "Families with Kids": ["zoo", "birch", "sea", "midway", "safari"],
            "Couples": ["cove", "cor", "gardens", "old", "birch"],
            "Solo/Budget": ["gardens", "old", "cove", "cor", "midway"],
            "First-Timers": ["zoo", "cove", "midway", "cor", "old"],
        }
        extras = {"zoo": "finish by the Lily Pond", "birch": "then Kellogg Park",
                  "sea": "sunset at Mission Bay", "midway": "walk the Embarcadero",
                  "safari": "ride the Africa Tram early", "cove": "walk the bluffs",
                  "cor": "stroll Orange Avenue", "gardens": "picnic on El Prado",
                  "old": "take the Trolley to Little Italy"}
        return "\n".join(f"- **Day {i}** · {SIGHTS[k].name}, {extras[k]}."
                         for i, k in enumerate(routes[traveler][:days], 1))
    return "I can help with a day-by-day itinerary, free stops, Zoo vs. Safari Park, playgrounds, food or rainy days. Try “Where can I get tacos?”"


def answer(history, key, traveler, days, diet, plan):
    if key:
        prompt = (
            "You are a San Diego travel concierge. Give concise, practical advice grouped by area. "
            "Prices are estimates. Never claim live availability. Respect these preferences. "
            f"Traveler {traveler}, {days} days, diet {diet}. Saved stops and days "
            f"{[(name, stop[0]) for name, stop in plan.items()]}. "
            f"Attractions {list(SIGHTS.values())}. Restaurants {dining(diet)}. Play areas {PLAY}."
        )
        try:
            with OpenAI(api_key=key, timeout=18, max_retries=0) as client:
                result = client.responses.create(model="gpt-4.1-mini", instructions=prompt,
                                                 input=history[-9:], store=False, max_output_tokens=650)
                if result.output_text.strip():
                    return result.output_text
        except Exception:
            # Provider errors can contain credentials. Keep them out of chat and logs.
            pass
    prefix = "OpenAI unavailable. Using the local guide.\n\n" if key else ""
    return prefix + local_answer(history[-1]["content"], traveler, days, diet)
