from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import get_session
from models import Student

app = FastAPI()
students = []

class StudentCreate(BaseModel):
    id: int
    name: str
    email: str
    department: str
    age: int = Field(gt=0)
    
#@app.get("/students")
#def list_students():
#    return students
@app.get("/students")
def list_students(session: Session = Depends(get_session)):
    statement = select(Student).order_by(Student.id)
    students = session.scalars(statement).all()

    return [
        {
            "id": student.id,
            "name": student.name,
            "email": student.email,
            "department": student.department,
            "age": student.age,
        }
        for student in students
    ]

@app.get("/")
def home():
    return {"message" : "CampusDiaries is running"}

#@app.post("/students", status_code = 201)
#def create_student(student: StudentCreate):
#    new_student = student.model_dump()

#    for existing_student in students:
 #       if existing_student['id'] == new_student['id']:
 #           raise HTTPException(status_code=409, detail="Student with this ID already exists")
 #   students.append(new_student)
 #   return new_student
@app.post("/students", status_code=201)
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
    except IntegrityError:
        session.rollback()
        raise

    return data

#@app.get("/students/{student_id}")
#def get_student(student_id: int):
#    for student in students:
#        if student['id'] == student_id:
#            return student
#   raise HTTPException(status_code=404, detail="Student not found")
@app.get("/students/{student_id}")
def get_student(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return {
        "id": student.id,
        "name": student.name,
        "email": student.email,
        "department": student.department,
        "age": student.age,
    }

# @app.delete("/students/{student_id}", status_code=204)
# def delete_student(student_id: int):
#     for student in students:
#         if(student['id'] == student_id):
#             students.remove(student)
#             return
#     raise HTTPException(status_code = 404, detail="Student not found")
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
    name: str
    email: str
    department: str
    age: int = Field(gt=0)

# @app.put("/students/{student_id}")
# def update_student(student_id: int, updates: StudentUpdate):
#     for student in students:
#         if student['id'] == student_id:
#             student.update(updates.model_dump())
#             return student
#     raise HTTPException(status_code = 404, detail="Student not found")
@app.put("/students/{student_id}")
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

    return {"id": student_id, **updates.model_dump()}
