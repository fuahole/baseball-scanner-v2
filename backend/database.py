from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

import time

DATABASE_URL = "postgresql://baseball:baseball@postgres/baseballcards"

# Retry until postgres becomes available
connected = False

while not connected:

    try:

        engine = create_engine(DATABASE_URL)

        connection = engine.connect()

        connection.close()

        connected = True

        print("DATABASE CONNECTED")

    except Exception as e:

        print("DATABASE NOT READY")

        print(e)

        time.sleep(3)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
