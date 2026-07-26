# Curated famous paintings, chosen for bold/saturated colour blocks that
# quantize well onto the 6-colour (black/white/yellow/red/blue/green) panel.
# Source: Wikimedia Commons Special:FilePath (public domain, stable direct URLs).

COMMONS_BASE = "https://commons.wikimedia.org/wiki/Special:FilePath/"

# Width requested from Commons thumbnailer. Kept modest on purpose: the panel
# is only 400x600, and a smaller download means less RAM/CPU spent decoding
# and resizing on a Pi 3B.
FETCH_WIDTH = 900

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
        "title": "Where Do We Come From? What Are We? Where Are We Going?",
        "artist": "Paul Gauguin",
        "file": "Paul_Gauguin_143.jpg",
    },
    {
        "title": "The Dream",
        "artist": "Henri Rousseau",
        "file": "Henri Rousseau - Le Rêve - Google Art Project.jpg",
    },
]

# --- Runtime settings -------------------------------------------------

# Seconds between rotations. E-ink panels have a finite full-refresh
# lifetime, so this defaults to a conservative interval rather than
# something aggressive like every few minutes.
ROTATE_SECONDS = 4 * 60 * 60  # 4 hours

# Panel is 400 (w) x 600 (h) in portrait. Landscape source images are
# rendered at 600x400 and auto-rotated by the driver's getbuffer().
PANEL_WIDTH = 400
PANEL_HEIGHT = 600

CACHE_DIR = "cache"
LOG_DIR = "logs"
STATE_FILE = "cache/state.json"

HTTP_USER_AGENT = "EinkGalleryBot/1.0 (Raspberry Pi picture frame; contact: mistreated@gmail.com)"
HTTP_TIMEOUT = 30
