CARD_VALUES = {

    ("Shohei Ohtani", "Topps Chrome", 2017): 45,

    ("Aaron Judge", "Topps Chrome", 2018): 25,

    ("Mike Trout", "Topps Chrome", 2012): 150,

    ("Mookie Betts", "Topps Chrome", 2014): 40,

    ("Ronald Acuna Jr", "Topps Chrome", 2018): 35
}

def get_card_value(

    player_name,

    brand,

    year
):

    key = (
        player_name,
        brand,
        year
    )

    return CARD_VALUES.get(key, 0)
