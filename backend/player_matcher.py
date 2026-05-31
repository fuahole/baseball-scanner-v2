from rapidfuzz import process


# LOAD PLAYER NAMES
with open(

    "player_names.txt",

    "r",

    encoding="utf-8"

) as f:

    PLAYER_NAMES = [

        line.strip()

        for line in f.readlines()

        if line.strip()
    ]


def extract_player(text):

    if not text:

        return "Unknown"

    lines = text.splitlines()

    best_score = 0

    best_name = "Unknown"

    for line in lines:

        line = line.strip()

        if not line:

            continue

        match = process.extractOne(

            line,

            PLAYER_NAMES,

            score_cutoff=60
        )

        if match:

            name, score, _ = match

            print(
                "LINE:",
                line
            )

            print(
                "MATCH:",
                name
            )

            print(
                "SCORE:",
                score
            )

            if score > best_score:

                best_score = score

                best_name = name

    print(
        "FINAL PLAYER:",
        best_name
    )

    return best_name
