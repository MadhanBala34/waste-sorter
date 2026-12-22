"""Optional backend for the waste sorter.

Serves index.html and a small JSON API:
  GET /api/bins                -> list of bins
  GET /api/items               -> all items (optionally ?bin=compost)
  GET /api/classify?q=yogurt   -> best matching item and its bin

Run locally:  pip install -r requirements.txt && python app.py
"""
import os
from flask import Flask, abort, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")

BINS = {
    "recycling": {"label": "Recycling", "desc": "Clean, dry paper, card, plastic bottles, cans, and cartons."},
    "compost": {"label": "Compost / food waste", "desc": "Food scraps, garden waste, and certified compostable items."},
    "glass": {"label": "Glass", "desc": "Bottles and jars, separated where your area asks for it."},
    "landfill": {"label": "Landfill / general waste", "desc": "Anything that cannot be recycled, composted, or taken elsewhere."},
    "hazardous": {"label": "Hazardous / special", "desc": "Chemicals, paint, batteries, and medicines. Take to a drop-off point."},
    "ewaste": {"label": "E-waste", "desc": "Anything with a plug, battery, or circuit board. Use a take-back scheme."},
}

# (name, bin, tip, aliases)
ITEMS = [
    ("Aluminium can", "recycling", "Rinse it. Crushing is fine.", ["soda can", "beer can", "tin can"]),
    ("Plastic bottle", "recycling", "Empty and rinse. Replace the cap.", ["water bottle", "pop bottle"]),
    ("Cardboard box", "recycling", "Flatten it. Remove tape where you can.", ["carton box", "shipping box"]),
    ("Newspaper", "recycling", "Keep it dry.", ["magazine", "paper"]),
    ("Paper", "recycling", "Office paper and envelopes are fine. Remove plastic windows.", ["envelope", "printer paper", "letter"]),
    ("Milk carton", "recycling", "Rinse and flatten.", ["tetra pak", "juice carton", "carton"]),
    ("Pizza box", "compost", "Only the clean parts. Greasy sections go in compost or landfill.", ["takeaway box"]),
    ("Tin foil", "recycling", "Scrunch it into a ball, clean if possible.", ["aluminium foil", "foil"]),
    ("Glass bottle", "glass", "Rinse. Lids can often go in recycling.", ["wine bottle", "jar", "beer bottle"]),
    ("Glass jar", "glass", "Rinse. Remove the lid.", ["pickle jar", "jam jar", "sauce jar"]),
    ("Food scraps", "compost", "Vegetable peels, leftovers, coffee grounds, eggshells.", ["vegetable peel", "leftovers", "coffee grounds", "eggshells", "fruit"]),
    ("Tea bag", "compost", "Check if it has a plastic seal. Remove the staple.", ["teabag"]),
    ("Garden waste", "compost", "Leaves, grass clippings, small prunings.", ["leaves", "grass", "clippings", "plants"]),
    ("Yogurt cup", "recycling", "Rinse. Check your local rules for film lids.", ["yoghurt pot", "yogurt pot", "yoghurt cup"]),
    ("Plastic bag", "landfill", "Most councils will not recycle these. Use store take-back bins if available.", ["carrier bag", "shopping bag", "bread bag"]),
    ("Styrofoam", "landfill", "Usually not recyclable in curbside bins.", ["polystyrene", "foam container", "foam cup"]),
    ("Chip packet", "landfill", "Foil-lined wrappers are not recyclable curbside.", ["crisp packet", "snack bag", "wrapper"]),
    ("Nappies", "landfill", "Wrap and put in general waste.", ["diaper", "diapers"]),
    ("Ceramics", "landfill", "Plates and mugs are not glass. Keep them out of the glass bin.", ["plate", "mug", "cup", "pottery"]),
    ("Mirror", "landfill", "Mirror glass is not recyclable with bottles.", ["glass mirror"]),
    ("Batteries (AA, AAA)", "hazardous", "Tape the ends. Use a battery drop-off point.", ["battery", "aa battery", "aaa battery", "lithium battery"]),
    ("Paint", "hazardous", "Take to a hazardous waste site. Never pour it down the drain.", ["paint tin", "wood stain", "varnish"]),
    ("Medicine", "hazardous", "Return to a pharmacy take-back scheme.", ["pills", "tablets", "drugs", "prescription"]),
    ("Motor oil", "hazardous", "Take to a recycling centre. Keep it sealed.", ["oil", "engine oil", "cooking oil"]),
    ("Aerosol can", "hazardous", "Empty, then check your local rules. Some areas take them with metal.", ["spray can", "deodorant", "hairspray"]),
    ("Fluorescent tube", "hazardous", "Contains mercury. Take to a drop-off point.", ["light tube", "neon", "cfl bulb"]),
    ("Phone", "ewaste", "Wipe the data first. Use a take-back or trade-in scheme.", ["smartphone", "mobile", "iphone", "android"]),
    ("Laptop", "ewaste", "Remove the battery if you can. Wipe the drive.", ["notebook", "computer", "pc"]),
    ("Charger cable", "ewaste", "Take to an e-waste drop-off point.", ["charger", "usb cable", "power cord", "cable"]),
    ("Small appliance", "ewaste", "Toaster, kettle, hairdryer. Take to a recycling centre.", ["toaster", "kettle", "hairdryer", "blender", "microwave"]),
    ("Lightbulb (LED)", "ewaste", "LEDs contain electronics. Take to a drop-off point.", ["led bulb", "bulb"]),
    ("Old TV or monitor", "ewaste", "Large electronics. Use a collection service or recycling centre.", ["television", "screen", "monitor"]),
    ("Printer cartridge", "ewaste", "Many retailers accept used cartridges for recycling.", ["ink cartridge", "toner"]),
]


def item_dict(item):
    name, bin_key, tip, aliases = item
    return {"name": name, "bin": bin_key, "bin_label": BINS[bin_key]["label"], "tip": tip}


def score(query, item):
    names = [item[0].lower()] + [a.lower() for a in item[3]]
    best = 0
    for n in names:
        if n == query:
            best = max(best, 3)
        elif n.startswith(query) or query.startswith(n):
            best = max(best, 2)
        elif query in n:
            best = max(best, 1)
    return best


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/bins")
def list_bins():
    return jsonify([{"key": k, **v} for k, v in BINS.items()])


@app.route("/api/items")
def list_items():
    bin_key = request.args.get("bin")
    items = [i for i in ITEMS if not bin_key or i[1] == bin_key]
    return jsonify([item_dict(i) for i in items])


@app.route("/api/classify")
def classify():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify({"error": "Provide a search term in ?q="}), 400
    ranked = sorted(
        ((score(query, i), i) for i in ITEMS),
        key=lambda pair: pair[0],
        reverse=True,
    )
    ranked = [(s, i) for s, i in ranked if s > 0]
    if not ranked:
        return jsonify({"match": None, "message": f'No match for "{query}". Put it in general waste if unsure.'}), 404
    best = item_dict(ranked[0][1])
    also = [item_dict(i)["name"] for _, i in ranked[1:4]]
    return jsonify({"match": best, "also_matches": also})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
