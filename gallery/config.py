# Curated famous paintings, chosen for bold/saturated colour blocks that
# quantize well onto the 6-colour (black/white/yellow/red/blue/green) panel.
# Source: Wikimedia Commons Special:FilePath (public domain, stable direct URLs).

COMMONS_BASE = "https://commons.wikimedia.org/wiki/Special:FilePath/"

# Width requested from the Commons thumbnailer, which only serves standard sizes
# (..., 500, 960, 1280, 1920, ...). 960 is plenty for a 400x600 panel and keeps
# decoding cheap on a Pi 3B. Very wide paintings need a larger "width" of their
# own, so that they are still at least 600 pixels tall.
FETCH_WIDTH = 960

# Optional keys for each painting:
#   "width":  download width, if FETCH_WIDTH is too small (see above)
#   "center": (x, y) from 0 to 1, the part to keep when cropping to the
#             portrait panel; (0.5, 0.5), the middle, if left out

PAINTINGS = [
    {
        "title": "The Starry Night",
        "artist": "Vincent van Gogh",
        "file": "Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg",
    },
    {
        "title": "Café Terrace at Night",
        "artist": "Vincent van Gogh",
        "file": "Van_Gogh_-_Terrasse_des_Cafés_an_der_Place_du_Forum_in_Arles_am_Abend1.jpeg",
    },
    {
        "title": "Sunflowers",
        "artist": "Vincent van Gogh",
        "file": "Vincent_Van_Gogh_0010.jpg",
    },
    {
        "title": "Bedroom in Arles",
        "artist": "Vincent van Gogh",
        "file": "Vincent_van_Gogh_-_De_slaapkamer_-_Google_Art_Project.jpg",
    },
    {
        "title": "Wheatfield with Crows",
        "artist": "Vincent van Gogh",
        "file": "Vincent_van_Gogh_-_Wheatfield_with_crows_-_Google_Art_Project.jpg",
        "width": 1280,
    },
    {
        "title": "The Great Wave off Kanagawa",
        "artist": "Katsushika Hokusai",
        "file": "Great_Wave_off_Kanagawa2.jpg",
    },
    {
        "title": "Red Fuji (South Wind, Clear Sky)",
        "artist": "Katsushika Hokusai",
        "file": "Red Fuji southern wind clear morning.jpg",
    },
    {
        "title": "The Kiss",
        "artist": "Gustav Klimt",
        "file": "Gustav_Klimt_016.jpg",
    },
    {
        "title": "Water Lilies",
        "artist": "Claude Monet",
        "file": "Claude_Monet_038.jpg",
        "width": 1920,
    },
    {
        "title": "Impression, Sunrise",
        "artist": "Claude Monet",
        "file": "Claude Monet, Impression, soleil levant.jpg",
    },
    {
        "title": "The Scream",
        "artist": "Edvard Munch",
        "file": "Edvard Munch, 1893, The Scream, oil, tempera and pastel on cardboard, 91 x 73 cm, National Gallery of Norway.jpg",
    },
    {
        "title": "Where Are You Going?",
        "artist": "Paul Gauguin",
        "file": "Paul_Gauguin_143.jpg",
    },
    {
        "title": "The Dream",
        "artist": "Henri Rousseau",
        "file": "Henri Rousseau - Le Rêve - Google Art Project.jpg",
    },
    {
        "title": "The Tower of Blue Horses",
        "artist": "Franz Marc",
        "file": "Franz Marc 029a.jpg",
    },
    {
        "title": "Blue Horse I",
        "artist": "Franz Marc",
        "file": "Franz Marc Blaues Pferd 1911.jpg",
    },
    {
        "title": "The Foxes",
        "artist": "Franz Marc",
        "file": "Franz Marc - The Foxes - Google Art Project.jpg",
    },
    {
        "title": "The Tiger",
        "artist": "Franz Marc",
        "file": "Franz Marc - Tiger - G 13320 - Lenbachhaus.jpg",
    },
    {
        "title": "Woman in Front of a Hat Shop",
        "artist": "August Macke",
        "file": "August Macke Hutladen.jpg",
    },
    {
        "title": "The Church at Auvers",
        "artist": "Vincent van Gogh",
        "file": "Vincent van Gogh - The Church in Auvers-sur-Oise, View from the Chevet - Google Art Project.jpg",
    },
    {
        "title": "Road with Cypress and Star",
        "artist": "Vincent van Gogh",
        "file": "Vincent van Gogh - Road with Cypress and Star - c. 12-15 May 1890.jpg",
    },
    {
        "title": "Portrait of Dr. Gachet",
        "artist": "Vincent van Gogh",
        "file": "Vincent van Gogh - Dr Paul Gachet - Google Art Project.jpg",
    },
    {
        "title": "Adele Bloch-Bauer II",
        "artist": "Gustav Klimt",
        "file": "Gustav Klimt 047.jpg",
    },
    {
        "title": "Portrait of Elisabeth Lederer",
        "artist": "Gustav Klimt",
        "file": "Gustav Klimt - Bildnis der Elisabeth Lederer (1914-1916).jpg",
    },
    {
        "title": "The Tree of Life",
        "artist": "Gustav Klimt",
        "file": "Klimt - Nine Cartoons for the Stoclet Frieze- Part 4, Part of the tree of life (1910-11).jpg",
    },
    {
        "title": "The Yellow Christ",
        "artist": "Paul Gauguin",
        "file": "Paul Gauguin - The Yellow Christ (Le Christ jaune) 1889.jpg",
    },
    {
        "title": "When Will You Marry?",
        "artist": "Paul Gauguin",
        "file": "Paul Gauguin, Nafea Faa Ipoipo? (When Will You Marry?) 1892, oil on canvas, 101 x 77 cm.jpg",
    },
    {
        "title": "Tahitian Woman with a Flower",
        "artist": "Paul Gauguin",
        "file": "Paul Gauguin - Tahitian Woman with a Flower - Google Art Project.jpg",
    },
    {
        "title": "Girl with a Pearl Earring",
        "artist": "Johannes Vermeer",
        "file": "1665 Girl with a Pearl Earring.jpg",
    },
    {
        "title": "The Milkmaid",
        "artist": "Johannes Vermeer",
        "file": "Johannes Vermeer - Het melkmeisje - Google Art Project.jpg",
    },
    {
        "title": "The Red Mill",
        "artist": "Piet Mondrian",
        "file": "Mondriaan Rode Molen.jpg",
    },
    {
        "title": "Mill in Sunlight",
        "artist": "Piet Mondrian",
        "file": "Mondriaan Molen bij zonlicht.jpg",
    },
    {
        "title": "Anxiety",
        "artist": "Edvard Munch",
        "file": "Edvard Munch - Anxiety - Google Art Project.jpg",
    },
    {
        "title": "The Girls on the Bridge",
        "artist": "Edvard Munch",
        "file": "Munch Girls on the pier.jpg",
    },
    {
        "title": "Myself: Portrait – Landscape",
        "artist": "Henri Rousseau",
        "file": "Henri Rousseau - Myself- Portrait – Landscape - Google Art Project.jpg",
    },
    {
        "title": "Jeanne Hébuterne in a Yellow Sweater",
        "artist": "Amedeo Modigliani",
        "file": "Amedeo Modigliani 025.jpg",
    },
    {
        "title": "Street, Berlin",
        "artist": "Ernst Ludwig Kirchner",
        "file": "Ernst Ludwig Kirchner, 1913, Street, Berlin, oil on canvas, 120.6 x 91.1 cm, MoMA.jpg",
    },
    {
        "title": "Potsdamer Platz",
        "artist": "Ernst Ludwig Kirchner",
        "file": "Ernst Ludwig Kirchner - Potsdamer Platz (1914).jpg",
    },
    {
        "title": "Champs de Mars: The Red Tower",
        "artist": "Robert Delaunay",
        "file": "Delaunay ChampDeMars.jpg",
    },
    {
        "title": "The Cardiff Team",
        "artist": "Robert Delaunay",
        "file": "Robert Delaunay, 1913, L'Équipe de Cardiff, oil on canvas, 326 × 208 cm, Musée d'Art Moderne de la ville de Paris.jpg",
    },
    {
        "title": "The Woodcutter",
        "artist": "Kazimir Malevich",
        "file": "Woodcutter by Kazimir Malevich.jpg",
    },
    {
        "title": "Divan Japonais",
        "artist": "Henri de Toulouse-Lautrec",
        "file": "(Albi) Le Divan japonais 1893 lithographie - Toulouse-Lautrec MTH.A3.jpg",
    },
    {
        "title": "The Circus",
        "artist": "Georges Seurat",
        "file": "Georges Seurat - The Circus - Google Art Project.jpg",
    },
    {
        "title": "The Eiffel Tower",
        "artist": "Georges Seurat",
        "file": "Georges Seurat - La Tour Eiffel (ca. 1889).jpg",
    },
    {
        "title": "The Cyclops",
        "artist": "Odilon Redon",
        "file": "Odilon Redon - The Cyclops, c. 1914.jpg",
    },
    {
        "title": "The Arnolfini Portrait",
        "artist": "Jan van Eyck",
        "file": "Van Eyck - Arnolfini Portrait.jpg",
    },
    {
        "title": "The Amida Falls",
        "artist": "Katsushika Hokusai",
        "file": "De Amida waterval langs de Kisokaido, AK-MAK-904.jpg",
    },
]

# --- Runtime settings -------------------------------------------------

# Seconds between rotations. E-ink panels have a finite full-refresh
# lifetime, so this defaults to a conservative interval rather than
# something aggressive like every few minutes.
ROTATE_SECONDS = 4 * 60 * 60  # 4 hours

# Panel is 400 (w) x 600 (h) in portrait. Other shapes are cropped to fit.
PANEL_WIDTH = 400
PANEL_HEIGHT = 600

# What the six inks really look like, measured on a Spectra 6 panel by the
# esp32-photoframe project (docs/MEASURED_PALETTE.md in aitjcize/esp32-photoframe).
# Panels vary a little, so adjust these if colours look off on yours.
INKS = {
    "black": (2, 2, 2),
    "white": (179, 182, 171),
    "yellow": (201, 184, 0),
    "red": (117, 10, 0),
    "blue": (0, 47, 107),
    "green": (33, 69, 40),
}

# Boost applied before converting to the six inks. 1.0 leaves the painting as is.
SATURATION = 1.5
CONTRAST = 1.1

CACHE_DIR = "cache"
LOG_DIR = "logs"
STATE_FILE = "cache/state.json"

HTTP_USER_AGENT = "EinkGalleryBot/1.1 (Raspberry Pi picture frame)"
HTTP_TIMEOUT = 30

# Pause between downloads, so that Wikimedia does not rate-limit us.
PREFETCH_PAUSE_SECONDS = 5

# How long to wait before trying again when no painting could be loaded.
RETRY_SECONDS = 5 * 60
