def describe_student(student):
    return f"{student['name']} studies in {student['department']}"

first_student = {
    "id" : 12,
    "name" : "John Doe",
    "email" : "john.doe@example.com",
    "department" : "Computer Science",
    "age" : 20
}
second_student = {
    "id" : 25,
    "name" : "Saerhak",
    "email" : "sartak.doe@example.com",
    "department" : "Computer Science",
    "age" : 20
}
third_student = {
    "id" : 30,
    "name" : "Ravin",
    "email" : "ravin.doe@example.com",
    "department" : "CSe",
    "age" : 20
}

description = describe_student(first_student);
print(description);


students = [first_student]
students.append(second_student)

def find_student(students, student_id):
    for student in students:
        if student['id'] == student_id:
            return student
    return None

print(find_student(students, 12))
print(find_student(students, 25))
print(find_student(students, 999))

def add_student(students, third_student):
    if(find_student(students,third_student['id']) is None):
        students.append(third_student)
        return third_student
    else:
        raise ValueError(f"Student with ID {third_student['id']} already exists.")


print(add_student(students, third_student))
print(len(students))

try:
    add_student(students, third_student)
except ValueError as error:
    print(error)

print(len(students))