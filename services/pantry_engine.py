from services.recipe_engine import search_recipes

def match_with_pantry(user_ingredients):
    recipes = search_recipes()

    matched = []

    for recipe in recipes:
        recipe_ingredients = recipe.get("ingredients", [])

        overlap = len(set(user_ingredients).intersection(recipe_ingredients))

        if overlap >= len(recipe_ingredients) - 2:
            matched.append(recipe)

    return matched