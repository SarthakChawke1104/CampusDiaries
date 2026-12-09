import os
from sqlalchemy.orm import Session

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

load_dotenv()

url = URL.create(
    "postgresql+psycopg",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.getenv("DB_HOST", "localhost"),
    port=5432,
    database=os.environ["DB_NAME"],
)

engine = create_engine(url)

def get_session():
    with Session(engine) as session:
        yield session