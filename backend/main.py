from fastapi import FastAPI, UploadFile, File, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from sqlalchemy import desc, asc
from database import SessionLocal, engine
from models import Base, Card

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

import os
import uuid
import shutil
import base64
import requests
import json

app = FastAPI()

Base.metadata.create_all(bind=engine)

FRONT_DIR = "/storage/fronts"
BACK_DIR = "/storage/backs"
THUMB_DIR = "/storage/thumbs"

os.makedirs(FRONT_DIR, exist_ok=True)
os.makedirs(BACK_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)

app.mount(
    "/storage",
    StaticFiles(directory="/storage"),
    name="storage"
)


def analyze_card_with_ai(image_path):

    try:

        with open(image_path, "rb") as f:

            image_b64 = base64.b64encode(
                f.read()
            ).decode("utf-8")

        response = requests.post(
            "http://192.168.1.123:11434/api/generate",
            json={
                "model": "llava:latest",
                "prompt": """
Identify this baseball card.

Return ONLY valid JSON.

{
  "player_name": "",
  "brand": "",
  "year": "",
  "card_number": "",
  "rookie": false,
  "confidence": 0.0
}
""",
                "images": [image_b64],
                "stream": False
            },
            timeout=120
        )

        result = response.json()

        raw_text = result.get(
            "response",
            ""
        ).strip()

        raw_text = raw_text.replace(
            "```json",
            ""
        )

        raw_text = raw_text.replace(
            "```",
            ""
        )

        raw_text = raw_text.strip()

        print("=== AI RESPONSE ===")
        print(raw_text)

        if not raw_text:
            return None

        try:

            return json.loads(raw_text)

        except Exception as e:

            print("JSON PARSE ERROR:", e)
            print("RAW AI TEXT:", raw_text)

            return None

    except Exception as e:

        print("AI ERROR:", e)

        return None


@app.get("/")
async def root():

    return {
        "status": "Baseball Scanner Running"
    }


@app.get("/cards")
async def get_cards(

    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1),
    search: str = "",
    sort_by: str = "recent",
    rookie_only: bool = False,
    review_only: bool = False

):

    db = SessionLocal()

    query = db.query(Card)

    # SEARCH

    if search:

        query = query.filter(
            Card.player_name.ilike(f"%{search}%")
        )

    # FILTERS

    if rookie_only:

        query = query.filter(
            Card.rookie == True
        )

    if review_only:

        query = query.filter(
            Card.review_needed == True
        )

    # SORTING

    if sort_by == "name":

        query = query.order_by(
            asc(Card.player_name)
        )

    elif sort_by == "value":

        query = query.order_by(
            desc(Card.estimated_value)
        )

    else:

        query = query.order_by(
            desc(Card.id)
        )

    # PAGINATION

    offset = (page - 1) * limit

    cards = query.offset(offset).limit(limit).all()

    results = []

    for card in cards:

        results.append({

            "id": card.id,

            "front_image": card.front_image,
            "back_image": card.back_image,
            "thumbnail_image": card.thumbnail_image,

            "player_name": card.player_name,
            "brand": card.brand,
            "year": card.year,
            "variation": card.variation,
            "card_number": card.card_number,

            "estimated_value": card.estimated_value,

            "rookie": card.rookie,
            "review_needed": card.review_needed,

            "ocr_score": card.ocr_score
        })

    db.close()

    return results


@app.get("/cards/{card_id}")
async def get_card(card_id: int):

    db = SessionLocal()

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:

        db.close()

        return {
            "error": "Card not found"
        }

    result = {

        "id": card.id,

        "front_image": card.front_image,
        "back_image": card.back_image,
        "thumbnail_image": card.thumbnail_image,

        "player_name": card.player_name,
        "brand": card.brand,
        "year": card.year,
        "variation": card.variation,
        "card_number": card.card_number,

        "estimated_value": card.estimated_value,

        "rookie": card.rookie,
        "review_needed": card.review_needed,

        "ocr_score": card.ocr_score
    }

    db.close()

    return result


@app.post("/upload")
async def upload_card(
    front: UploadFile = File(...),
    back: UploadFile = File(...)
):

    db = SessionLocal()

    try:

        unique_id = str(uuid.uuid4())

        front_filename = f"{unique_id}_front.jpg"
        back_filename = f"{unique_id}_back.jpg"
        thumb_filename = f"{unique_id}_thumb.jpg"

        front_path = os.path.join(
            FRONT_DIR,
            front_filename
        )

        back_path = os.path.join(
            BACK_DIR,
            back_filename
        )

        thumb_path = os.path.join(
            THUMB_DIR,
            thumb_filename
        )

        with open(front_path, "wb") as f:
            shutil.copyfileobj(front.file, f)

        with open(back_path, "wb") as f:
            shutil.copyfileobj(back.file, f)

        create_thumbnail(
            front_path,
            thumb_path
        )

        print("=== RUNNING OCR ===")

        ocr_result = extract_best_ocr(
            back_path
        )

        print(ocr_result)

        raw_brand = extract_brand(
            ocr_result["text"]
        )

        brand = normalize_brand(
            raw_brand
        )

        variation = extract_variation(
            ocr_result["text"]
        )

        card_number = extract_card_number(
            ocr_result["text"]
        )

        year = extract_year(
            ocr_result["text"]
        )

        rookie = detect_rookie(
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

        ai_result = None

        print("=== RUNNING AI ===")

        ai_result = analyze_card_with_ai(
            front_path
        )

        print(ai_result)

        if ai_result:

            player_name = (
                ai_result.get("player_name")
                or player_name
            )

            brand = (
                ai_result.get("brand")
                or brand
            )

            year = (
                ai_result.get("year")
                or year
            )

            card_number = (
                ai_result.get("card_number")
                or card_number
            )

            if ai_result.get("rookie") is not None:

                rookie = ai_result.get(
                    "rookie"
                )

        estimated_value = get_card_value(
            player_name,
            brand,
            year
        )

        review_needed = (
            ocr_result["score"] < 400
        )

        card = Card(

            filename=front_filename,

            front_image=f"/storage/fronts/{front_filename}",

            back_image=f"/storage/backs/{back_filename}",

            thumbnail_image=f"/storage/thumbs/{thumb_filename}",

            player_name=player_name,

            brand=brand,

            variation=variation,

            card_number=card_number,

            year=year,

            rookie=rookie,

            estimated_value=estimated_value,

            review_needed=review_needed,

            ocr_text=ocr_result["text"],

            ocr_score=ocr_result["score"],

            rotation=ocr_result["angle"]
        )

        db.add(card)

        db.commit()

        db.refresh(card)

        return {

            "success": True,

            "card_id": card.id,

            "player_name": player_name,

            "brand": brand,

            "year": year,

            "ocr_score": ocr_result["score"],

            "ai_used": ai_result is not None
        }

    except Exception as e:

        print("UPLOAD ERROR:", e)

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

    finally:

        db.close()


@app.put("/cards/{card_id}")
async def update_card(
    card_id: int,
    payload: dict
):

    db = SessionLocal()

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:

        db.close()

        return {
            "error": "Card not found"
        }

    card.player_name = payload.get(
        "player_name",
        ""
    )

    card.brand = payload.get(
        "brand",
        ""
    )

    card.year = payload.get(
        "year",
        ""
    )

    card.variation = payload.get(
        "variation",
        ""
    )

    card.card_number = payload.get(
        "card_number",
        ""
    )

    card.estimated_value = payload.get(
        "estimated_value",
        0
    )

    card.rookie = payload.get(
        "rookie",
        False
    )

    card.review_needed = payload.get(
        "review_needed",
        False
    )

    db.commit()

    db.close()

    return {
        "success": True
    }


@app.delete("/cards/{card_id}")
async def delete_card(card_id: int):

    db = SessionLocal()

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:

        db.close()

        return {
            "error": "Card not found"
        }

    db.delete(card)

    db.commit()

    db.close()

    return {
        "success": True
    }


@app.get("/stats")
async def get_stats():

    db = SessionLocal()

    cards = db.query(Card).all()

    total_cards = len(cards)

    total_value = sum(
        card.estimated_value or 0
        for card in cards
    )

    needs_review = sum(
        1 for card in cards
        if card.review_needed
    )

    brands = {}

    for card in cards:

        if not card.brand:
            continue

        brands[card.brand] = (
            brands.get(
                card.brand,
                0
            ) + 1
        )

    top_brand = "None"

    if brands:

        top_brand = max(
            brands,
            key=brands.get
        )

    db.close()

    return {

        "total_cards": total_cards,

        "total_value": total_value,

        "needs_review": needs_review,

        "top_brand": top_brand
    }