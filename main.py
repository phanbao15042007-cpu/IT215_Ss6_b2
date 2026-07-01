from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# ==========================
# Dữ liệu mẫu
# ==========================
students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


# ==========================
# Model
# ==========================
class Student(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


# ==========================
# POST /students
# ==========================
@app.post("/students")
def create_student(student: Student):
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(status_code=400, detail="Student code already exists")

    new_student = {
        "id": len(students) + 1,
        **student.model_dump()
    }

    students.append(new_student)

    return {
        "message": "Student created successfully",
        "data": new_student
    }


# ==========================
# GET /students
# ==========================
@app.get("/students")
def get_students(
    keyword: str = None,
    min_age: int = None,
    max_age: int = None
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            s for s in result
            if keyword in s["name"].lower()
            or keyword in s["code"].lower()
            or keyword in s["email"].lower()
        ]

    if min_age is not None:
        result = [
            s for s in result
            if s["age"] >= min_age
        ]

    if max_age is not None:
        result = [
            s for s in result
            if s["age"] <= max_age
        ]

    return result


# ==========================
# GET /students/{student_id}
# ==========================
@app.get("/students/{student_id}")
def get_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s

    raise HTTPException(status_code=404, detail="Student not found")


# ==========================
# PUT /students/{student_id}
# ==========================
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    for index, s in enumerate(students):
        if s["id"] == student_id:

            # Kiểm tra code trùng
            for other in students:
                if other["id"] != student_id and other["code"] == student.code:
                    raise HTTPException(
                        status_code=400,
                        detail="Student code already exists"
                    )

            students[index] = {
                "id": student_id,
                **student.model_dump()
            }

            return {
                "message": "Student updated successfully",
                "data": students[index]
            }

    raise HTTPException(status_code=404, detail="Student not found")


# ==========================
# DELETE /students/{student_id}
# ==========================
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            deleted = students.pop(index)
            return {
                "message": "Student deleted successfully",
                "data": deleted
            }

    raise HTTPException(status_code=404, detail="Student not found")