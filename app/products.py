"""A small made-up product catalog, so the search tool works with no account or key.

The prices are sample data. Step 3's last section shows how to swap in a real shop search.
"""
CATALOG = [
    {"name": "Ceramic pour-over dripper and server set", "price_sgd": 48.00, "tags": ["coffee", "pour-over", "kitchen", "japan"]},
    {"name": "Gooseneck kettle, 0.8 L", "price_sgd": 59.00, "tags": ["coffee", "pour-over", "kitchen", "tea"]},
    {"name": "Single-origin coffee beans sampler, 3 x 100 g", "price_sgd": 32.00, "tags": ["coffee", "beans", "food"]},
    {"name": "Hand coffee grinder with ceramic burrs", "price_sgd": 75.00, "tags": ["coffee", "grinder", "kitchen"]},
    {"name": "Matcha starter kit with bamboo whisk", "price_sgd": 42.00, "tags": ["tea", "matcha", "japan", "kitchen"]},
    {"name": "Hinoki wood bath mat", "price_sgd": 39.00, "tags": ["japan", "home", "bathroom", "housewarming"]},
    {"name": "Noren door curtain, indigo", "price_sgd": 35.00, "tags": ["japan", "home", "decor", "housewarming"]},
    {"name": "Kyoto travel photo book", "price_sgd": 28.00, "tags": ["japan", "kyoto", "travel", "book"]},
    {"name": "Potted snake plant with ceramic pot", "price_sgd": 30.00, "tags": ["plant", "home", "housewarming", "decor"]},
    {"name": "Scented soy candle, yuzu", "price_sgd": 26.00, "tags": ["candle", "home", "housewarming", "japan"]},
    {"name": "Linen apron", "price_sgd": 34.00, "tags": ["kitchen", "cooking", "home"]},
    {"name": "Running cap, lightweight", "price_sgd": 25.00, "tags": ["running", "sport", "fitness"]},
]

def search_products(query:str, max_price_sgd: float) -> list[dict]:
    """Return up to 5 catalog items that match the query and fit the budget"""
    words = query.lower().split()
    matches = []
    for product in CATALOG:
        # concats lowercased name and tags in single string:
        # 1. same as ...$product["tags"] in php > ["linen apron", "kitchen", "cooking", "home"]
        # 2. same as implode(" ", $items) in php > "linen apron kitchen cooking home"
        text = " ".join([product["name"].lower(), *product["tags"]])
        # counts how many search words appear in the product's text: 
        # generator expression
        # (word in text) runs for each search word, returns 1 if its found in product text, else return 0
        # sum is retuned 
        score = sum(word in text for word in words)
        if score > 0 and product["price_sgd"] <= max_price_sgd:
            matches.append((score, product))
    # lambda: small, nameless, single-lined function
    matches.sort(key=lambda match: (-match[0], match[1]["price_sgd"]))
    return [product for _, product in matches[:5]]