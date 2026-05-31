import os
from database import SessionLocal
from models import Card

from image_processor import (
    extract_best_ocr,
    create_thumbnail
)

from metadata_parser import (
    extract_brand,
    extract_year,
    detect_rookie
)

from variation_parser import extract_variation
from card_number_parser import extract_card_number
from player_matcher import extract_player
from card_values import get_card_value
from brand_mapper import normalize_brand

FRONT_DIR = "/storage/fronts"
BACK_DIR = "/storage/backs"
THUMB_DIR = "/storage/thumbs"

db = SessionLocal()

back_files = os.listdir(BACK_DIR)

for back_file in back_files:

    if not back_file.endswith(".jpg"):
        continue

    card_id = back_file.replace("_back.jpg", "")

    front_path = os.path.join(
        FRONT_DIR,
        f"{card_id}_front.jpg"
    )

    back_path = os.path.join(
        BACK_DIR,
        back_file
    )

    thumb_path = os.path.join(
        THUMB_DIR,
        f"{card_id}_thumb.jpg"
    )

    if not os.path.exists(front_path):
        print(f"Missing front for {card_id}")
        continue

    if not os.path.exists(thumb_path):

        try:
            create_thumbnail(
                front_path,
                thumb_path
            )

        except Exception as e:
            print(f"Thumbnail error: {e}")

    print(f"\nProcessing {card_id}")

    try:

        ocr_result = extract_best_ocr(
            back_path
        )

        raw_brand = extract_brand(
            ocr_result["text"]
        )

        brand = normalize_brand(
            raw_brand
        )

        year = extract_year(
            ocr_result["text"]
        )

        rookie = detect_rookie(
            ocr_result["text"]
        )

        variation = extract_variation(
            ocr_result["text"]
        )

        card_number = extract_card_number(
            ocr_result["text"]
        )

        player_text = (
            ocr_result["top_text"]
            + "\n" +
            ocr_result["middle_text"]
        )

        player_name = extract_player(
            player_text
        )

        estimated_value = get_card_value(
            player_name,
            brand,
            year
        )

        review_needed = (
            ocr_result["score"] < 400
        )

        existing = db.query(Card).filter(
            Card.filename == card_id
        ).first()

        if existing:
            print(f"Skipping existing {card_id}")
            continue

        card = Card(

            filename=card_id,

            front_image=front_path,

            back_image=back_path,

            thumbnail_image=thumb_path,

            ocr_text=ocr_result["text"],

            rotation=ocr_result["angle"],

            ocr_score=ocr_result["score"],

            review_needed=review_needed,

            brand=brand,

            variation=variation,

            card_number=card_number,

            player_name=player_name,

            year=year,

            rookie=rookie,

            estimated_value=estimated_value
        )

        db.add(card)
        db.commit()

        print(f"Recovered {player_name}")

    except Exception as e:

        print(f"ERROR on {card_id}: {e}")

db.close()

print("\nRecovery complete")
