VARIATIONS = {

    "refractor": "Refractor",

    "x-fractor": "X-Fractor",

    "sepia": "Sepia",

    "sapphire": "Sapphire",

    "prism": "Prism",

    "mojo": "Mojo",

    "pink": "Pink",

    "gold": "Gold",

    "silver": "Silver",

    "rainbow": "Rainbow",

    "auto": "Autograph",

    "autograph": "Autograph"
}


def extract_variation(text):

    if not text:

        return None

    text_lower = text.lower()

    for key, value in VARIATIONS.items():

        if key in text_lower:

            return value

    return None
