from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


DATABASE_URL = "postgresql+psycopg2://postgres:%40%2320090505%40%23@localhost:5432/hometask"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_my_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()