BRAND_MAP = {

    "chrome": "Topps Chrome",

    "topps chrome": "Topps Chrome",

    "bowman chrome": "Bowman Chrome",

    "bowman": "Bowman",

    "heritage": "Topps Heritage",

    "stadium club": "Topps Stadium Club",

    "finest": "Topps Finest",

    "prizm": "Panini Prizm",

    "optic": "Donruss Optic"
}


def normalize_brand(brand):

    if not brand:

        return "Unknown"

    brand_lower = brand.lower().strip()

    for key, value in BRAND_MAP.items():

        if key in brand_lower:

            return value

    return brand
