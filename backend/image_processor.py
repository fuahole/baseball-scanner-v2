import cv2
import pytesseract

from PIL import Image, ImageOps


def split_image_regions(image):

    height, width = image.shape[:2]

    top = image[
        0:int(height * 0.25),
        :
    ]

    middle = image[
        int(height * 0.25):int(height * 0.75),
        :
    ]

    bottom = image[
        int(height * 0.75):height,
        :
    ]

    return top, middle, bottom


def preprocess_image(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    gray = cv2.GaussianBlur(
        gray,
        (3, 3),
        0
    )

    thresh = cv2.threshold(

        gray,

        0,

        255,

        cv2.THRESH_BINARY +
        cv2.THRESH_OTSU

    )[1]

    return thresh


def run_ocr(image):

    config = (
        "--oem 3 --psm 6"
    )

    text = pytesseract.image_to_string(

        image,

        config=config
    )

    return text


def score_text(text):

    if not text:

        return 0

    score = 0

    score += len(text)

    keywords = [

        "TOPPS",
        "BOWMAN",
        "CHROME",
        "ROOKIE",
        "RC",
        "AUTO",
        "REFRACTOR",
        "PITCHER",
        "OUTFIELDER",
        "YANKEES",
        "DODGERS",
        "RED SOX"
    ]

    upper = text.upper()

    for word in keywords:

        if word in upper:

            score += 100

    return score


def extract_best_ocr(image_path):

    original = cv2.imread(
        image_path
    )

    results = []

    rotations = [

        (0, original),

        (
            90,
            cv2.rotate(
                original,
                cv2.ROTATE_90_CLOCKWISE
            )
        ),

        (
            180,
            cv2.rotate(
                original,
                cv2.ROTATE_180
            )
        ),

        (
            270,
            cv2.rotate(
                original,
                cv2.ROTATE_90_COUNTERCLOCKWISE
            )
        )
    ]

    for angle, rotated in rotations:

        processed = preprocess_image(
            rotated
        )

        text = run_ocr(
            processed
        )

        top, middle, bottom = split_image_regions(
            processed
        )

        top_text = run_ocr(top)

        middle_text = run_ocr(middle)

        bottom_text = run_ocr(bottom)

        score = score_text(text)

        results.append({

            "text": text,

            "top_text": top_text,

            "middle_text": middle_text,

            "bottom_text": bottom_text,

            "angle": angle,

            "score": score
        })

    best = max(

        results,

        key=lambda x: x["score"]
    )

    return best


def create_thumbnail(

    image_path,

    output_path,

    size=(300, 420)
):

    try:

        image = Image.open(
            image_path
        )

        image = ImageOps.exif_transpose(image)

        image.thumbnail(size)

        image.save(

            output_path,

            "JPEG",

            quality=85
        )

        print(
            "Thumbnail created:",
            output_path
        )

    except Exception as e:

        print(
            "Thumbnail error:",
            e
        )
