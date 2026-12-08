from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, ConfigDict, Field, EmailStr

from database import get_session
from models import Student

app = FastAPI()
#students = []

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

#@app.get("/students")
#def list_students():
#    return students
@app.get("/students", response_model=list[StudentRead])
def list_students(
    department: str | None = None,
    session: Session = Depends(get_session),
):
    statement = select(Student).order_by(Student.id)

    if department is not None:
        statement = statement.where(Student.department == department)

    return session.scalars(statement).all()

#@app.post("/students", status_code = 201)
#def create_student(student: StudentCreate):
#    new_student = student.model_dump()

#    for existing_student in students:
 #       if existing_student['id'] == new_student['id']:
 #           raise HTTPException(status_code=409, detail="Student with this ID already exists")
 #   students.append(new_student)
 #   return new_student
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
    except IntegrityError:
        session.rollback()
        raise

    session.refresh(new_student)
    return new_student

#@app.get("/students/{student_id}")
#def get_student(student_id: int):
#    for student in students:
#        if student['id'] == student_id:
#            return student
#   raise HTTPException(status_code=404, detail="Student not found")
#--------------------------------------------
# @app.get("/students/{student_id}")
# def get_student(student_id: int, session: Session = Depends(get_session)):
#     student = session.get(Student, student_id)

#     if student is None:
#         raise HTTPException(status_code=404, detail="Student not found")

#     return {
#         "id": student.id,
#         "name": student.name,
#         "email": student.email,
#         "department": student.department,
#         "age": student.age,
#     }
#--------------------------------------------
@app.get("/students/{student_id}", response_model=StudentRead)
def get_student(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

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
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1)
    email: EmailStr
    department: str = Field(min_length=1)
    age: int = Field(gt=0)

# @app.put("/students/{student_id}")
# def update_student(student_id: int, updates: StudentUpdate):
#     for student in students:
#         if student['id'] == student_id:
#             student.update(updates.model_dump())
#             return student
#     raise HTTPException(status_code = 404, detail="Student not found")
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
