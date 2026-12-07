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