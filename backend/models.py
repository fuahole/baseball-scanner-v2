from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Boolean

from database import Base


class Card(Base):

    __tablename__ = "cards"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    filename = Column(String)

    front_image = Column(String)

    back_image = Column(String)

    ocr_text = Column(String)

    rotation = Column(Integer)

    review_needed = Column(Boolean)

    ocr_score = Column(Integer)

    brand = Column(String)

    variation = Column(String)

    card_number = Column(String)

    player_name = Column(String)

    year = Column(String)

    rookie = Column(Boolean)

    estimated_value = Column(Integer)

    thumbnail_image = Column(String)
