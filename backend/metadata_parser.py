import re


BRANDS = [

    "Topps Chrome",

    "Bowman Chrome",

    "Topps Heritage",

    "Topps Stadium Club",

    "Topps Finest",

    "Panini Prizm",

    "Donruss Optic",

    "Bowman",

    "Topps",

    "Panini",

    "Donruss",

    "Upper Deck",

    "Fleer",

    "BBM",

    "Epoch",

    "Calbee"
]


def extract_brand(text):

    if not text:

        return None

    text_lower = text.lower()

    # DIRECT BRAND MATCHES
    for brand in BRANDS:

        if brand.lower() in text_lower:

            return brand

    # DOMAIN INFERENCE
    if "chrome" in text_lower:

        return "Topps Chrome"

    if "prizm" in text_lower:

        return "Panini Prizm"

    if "optic" in text_lower:

        return "Donruss Optic"

    return None


def extract_year(text):

    if not text:

        return None

    # PRIORITY:
    # COPYRIGHT / © YEAR

    copyright_match = re.search(

        r"(?:©|\(C\)|COPYRIGHT)\s*(19\d{2}|20\d{2})",

        text,

        re.IGNORECASE
    )

    if copyright_match:

        return copyright_match.group(1)

    # FALLBACK:
    # GENERIC YEAR SEARCH

    years = re.findall(

        r"(19\d{2}|20\d{2})",

        text
    )

    if years:

        # RETURN MOST RECENT YEAR
        return sorted(years)[-1]

    return None


def detect_rookie(text):

    if not text:

        return False

    text_lower = text.lower()

    rookie_terms = [

        "rookie",

        "rc"
    ]

    for term in rookie_terms:

        if term in text_lower:

            return True

    return False
