from services.flavor_engine import get_pairings

def suggest_substitute(missing_ingredient):
    pairings = get_pairings(missing_ingredient)

    if pairings:
        return pairings[0]

    return None