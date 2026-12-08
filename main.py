from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
students = []

class StudentCreate(BaseModel):
    id: int
    name: str
    email: str
    department: str
    age: int = Field(gt=0)
    
@app.get("/students")
def list_students():
    return students

@app.get("/")
def home():
    return {"message" : "CampusDiaries is running"}

@app.post("/students", status_code = 201)
def create_student(student: StudentCreate):
    new_student = student.model_dump()

    for existing_student in students:
        if existing_student['id'] == new_student['id']:
            raise HTTPException(status_code=409, detail="Student with this ID already exists")
    students.append(new_student)
    return new_student

@app.get("/students/{student_id}")
def get_student(student_id: int):
    for student in students:
        if student['id'] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")

@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int):
    for student in students:
        if(student['id'] == student_id):
            students.remove(student)
            return
    raise HTTPException(status_code = 404, detail="Student not found")

class StudentUpdate(BaseModel):
    name: str
    email: str
    department: str
    age: int = Field(gt=0)

@app.put("/students/{student_id}")
def update_student(student_id: int, updates: StudentUpdate):
    for student in students:
        if student['id'] == student_id:
            student.update(updates.model_dump())
            return student
    raise HTTPException(status_code = 404, detail="Student not found")

