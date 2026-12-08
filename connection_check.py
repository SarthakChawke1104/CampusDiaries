from getpass import getpass
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session
from models import Student

url = URL.create(
    "postgresql+psycopg",
    username=input("Database username: "),
    password=getpass("Database password: "),
    host="localhost",
    port=5432,
    database="campusdiaries",
)

engine = create_engine(url)

with Session(engine) as session:
    student = session.get(Student, 3)

    if student is None:
        print("Student not found")
    else:
        session.delete(student)
        session.commit()
        print("Student deleted")