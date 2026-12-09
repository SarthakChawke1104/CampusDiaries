from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, ConfigDict, Field, EmailStr
from psycopg.errors import UniqueViolation

from database import get_session
from models import Student

app = FastAPI()

class StudentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    name: str = Field(min_length=1)
    email: EmailStr
    department: str = Field(min_length=1)
    age: int = Field(gt=0)

class StudentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    department: str
    age: int

@app.get("/students", response_model=list[StudentRead])
def list_students(
    department: str | None = None,
    session: Session = Depends(get_session),
):
    statement = select(Student).order_by(Student.id)

    if department is not None:
        statement = statement.where(Student.department == department)

    return session.scalars(statement).all()

@app.post("/students", status_code=201, response_model=StudentRead)
def create_student(
    student: StudentCreate,
    session: Session = Depends(get_session),
):
    if session.get(Student, student.id) is not None:
        raise HTTPException(
            status_code=409,
            detail="Student with this ID already exists",
        )

    data = student.model_dump()
    new_student = Student(**data)

    try:
        session.add(new_student)
        session.commit()
    except IntegrityError as exc:
        session.rollback()

        if isinstance(exc.orig, UniqueViolation):
            raise HTTPException(
                status_code=409,
                detail="Student with this ID already exists",
            )

        raise

    session.refresh(new_student)
    return new_student

@app.get("/students/{student_id}", response_model=StudentRead)
def get_student(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

@app.delete("/students/{student_id}", status_code=204)
def delete_student(
    student_id: int,
    session: Session = Depends(get_session),
):
    student = session.get(Student, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    try:
        session.delete(student)
        session.commit()
    except IntegrityError:
        session.rollback()
        raise

    return

class StudentUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1)
    email: EmailStr
    department: str = Field(min_length=1)
    age: int = Field(gt=0)

@app.put("/students/{student_id}", response_model=StudentRead)
def update_student(
    student_id: int,
    updates: StudentUpdate,
    session: Session = Depends(get_session),
):
    student = session.get(Student, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updates.name
    student.email = updates.email
    student.department = updates.department
    student.age = updates.age

    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise

    session.refresh(student)
    return student
