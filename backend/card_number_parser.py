import re


INVALID_PREFIXES = [

    "ANGELS",

    "DODGERS",

    "YANKEES",

    "SOX",

    "CUBS"
]


CARD_NUMBER_PATTERNS = [

    r"\b[A-Z]{2,10}-\d{1,4}\b",

    r"\b[A-Z]{1,10}\d{1,4}\b",

    r"#\d{1,4}"
]


def extract_card_number(text):

    if not text:

        return None

    text = text.upper()

    for pattern in CARD_NUMBER_PATTERNS:

        matches = re.findall(

            pattern,

            text
        )

        if matches:

            matches = sorted(

                matches,

                key=len,

                reverse=True
            )

            for match in matches:

                invalid = False

                for prefix in INVALID_PREFIXES:

                    if match.startswith(prefix):

                        invalid = True

                        break

                if not invalid:

                    return match

    return None
