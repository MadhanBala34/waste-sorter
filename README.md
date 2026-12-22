Waste Sorter

Where does it go? A small web app that tells you which bin a household item belongs in. Type an item such as "yogurt cup" or "batteries," or browse items by bin, and it shows where to put it along with a short preparation tip, such as rinsing a container or removing a battery's tape.

The app is a single HTML page that works in any modern browser, on phones and desktops, with no sign-in and no data sent anywhere. An optional Flask backend provides the same information as a JSON API.

Features

• Instant search. Type any item and get the best match. Partial words and common alternative names, such as "pop bottle" for "plastic bottle," also work.
• Clear bin answers. Each result shows the bin, color-coded to match, and a one-line tip.
• Other matches. When more than one item fits, the page lists up to three alternatives.
• Browse by bin. Select a bin to see every item it covers.
• Accessible design. Large text, high-contrast focus outlines, keyboard support, and respect for reduced-motion settings.
• Dark mode. Follows your system setting automatically.
• Optional API. A Flask backend exposes the data as JSON for other apps or devices.

The bins

Bin Color Examples
Recycling Blue Aluminium cans, plastic bottles, cardboard, paper, milk cartons
Compost / food waste Green Food scraps, tea bags, garden waste, pizza boxes (clean parts)
Glass Teal Bottles and jars
Landfill / general waste Grey Plastic bags, Styrofoam, chip packets, nappies, ceramics, mirrors
Hazardous / special Red Batteries, paint, medicine, motor oil, aerosol cans, fluorescent tubes
E-waste Purple Phones, laptops, chargers, small appliances, LED bulbs, old TVs, printer cartridges

Each bin's color appears in the search result, the bin card, and the item list, so the link between an item and its bin is easy to see at a glance.

Project structure

waste-sorter/
├── index.html # The web app (all HTML, CSS, and JavaScript in one file)
├── app.py # Optional Flask backend with the JSON API
├── requirements.txt # Python dependencies for the backend
└── README.md # This file

You only need index.html to run the site. The other files are optional.

Running locally

Option 1: Open the page directly

1. Download or clone this repository.
2. Double-click index.html to open it in your browser.

That's all you need. The page has no build step and no dependencies apart from the web fonts it loads from Google Fonts.

Option 2: Run with the backend

Requires Python 3.9 or newer.

git clone https://github.com/YOUR-USERNAME/waste-sorter.git
cd waste-sorter
python -m venv .venv
source .venv/bin/activate # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py

Then open http://localhost:5000 in your browser. The app runs on port 5000 by default. To change the port, set the PORT environment variable before starting it.

API reference

The backend returns JSON. All endpoints accept GET requests.

GET /api/bins

Returns the list of bins.

[
  {
    "key": "recycling",
    "label": "Recycling",
    "desc": "Clean, dry paper, card, plastic bottles, cans, and cartons."
  }
]

GET /api/items

Returns all items. To filter by bin, add the bin query parameter.

• /api/items returns every item.
• /api/items?bin=compost returns only compost items.
[
  {
    "name": "Tea bag",
    "bin": "compost",
    "bin_label": "Compost / food waste",
    "tip": "Check if it has a plastic seal. Remove the staple."
  }
]

GET /api/classify?q=<item>

Finds the best match for an item.

• q is required. Matching ignores capitalization and works on partial names and aliases.

Successful request (200):

{
  "match": {
    "name": "Yogurt cup",
    "bin": "recycling",
    "bin_label": "Recycling",
    "tip": "Rinse. Check your local rules for film lids."
  },
  "also_matches": ["Food scraps"]
}

No match (404):

{
  "match": null,
  "message": "No match for \"xyz\". Put it in general waste if unsure."
}

Missing query (400):

{ "error": "Provide a search term in ?q=" }

Example with curl:

curl "http://localhost:5000/api/classify?q=batteries"

Deploying

The static site on GitHub Pages

This is the simplest way to share the app with a link.

1. Create a public repository named waste-sorter on GitHub.
2. Upload index.html. The file name must be exactly index.html.
3. Go to Settings > Pages.
4. Under Source, choose Deploy from a branch, then select main and / (root), and click Save.
5. After a minute or two, the site is live at https://YOUR-USERNAME.github.io/waste-sorter/.

GitHub Pages serves static files only. It cannot run app.py.

The backend on a Python host

To run the API online, use a host that supports Python, such as Render or Railway.

1. Connect the repository to the host.
2. Set the build command to pip install -r requirements.txt.
3. Set the start command to python app.py.
4. The host supplies the PORT environment variable automatically.

Once deployed, index.html is available at the root URL, and the API is available under /api/.

For a production server, replace the development server with a WSGI server such as Gunicorn: gunicorn app:app. Add gunicorn to requirements.txt and use that command as the start command.

Customizing

Adding or changing items

Items are defined in two places. Keep them in sync if you change one:

• index.html: the ITEMS array in the <script> section. Each entry is [name, bin, tip, aliases].
• app.py: the ITEMS list. Each entry is (name, bin, tip, [aliases]).

To add an item, append a new entry. The bin value must match a key in BINS: recycling, compost, glass, landfill, hazardous, or ewaste.

Adjusting for your local rules

Recycling rules vary by city and country. Before you publish, check the items against your local waste authority's guidance and edit the bin and tip values to match. Items marked as "check your local rules" in the tips are the most likely to differ.

Changing colors

The bin colors are CSS variables at the top of index.html, in the :root block (--recycling, --compost, and so on). The dark-mode values appear in the prefers-color-scheme: dark block.

Limitations

• Keyword matching only. The app matches item names and aliases. It cannot identify an object from a photo. Adding image recognition would need a separate classification service.
• Limited coverage. The app includes about 40 common items. Unrecognized items return "no match" rather than a guess.
• Local rules vary. The guidance reflects general practice. Always check your local waste authority when in doubt.
• No data storage. The app does not save what you search for or track your sorting history.

Contributing

Suggestions and pull requests are welcome. Good starting points include:

• Adding items that people search for often
• Correcting tips or bin assignments for a specific region
• Translating the interface
• Adding a photo-based option with a suitable classification service     
project  ::https://claude.ai/code/artifact/dc5a1a8a-d134-41ca-871a-49170da7a4d8
