from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]
class Course(BaseModel):
    code: str
    name: str
    duration: int
    fee: int

@app.post("/courses")
def add_course(course: Course):
    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Course code already exists")

    if course.name.strip() == "":
        raise HTTPException(status_code=400, detail="Course name cannot be empty")
    if course.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be greater than 0")
    if course.fee < 0:
        raise HTTPException(status_code=400, detail="Fee must be >= 0")

    new_id = courses[-1]["id"] + 1 if courses else 1
    new_course = {"id": new_id, **course.dict()}
    courses.append(new_course)
    return new_course

@app.get("/courses")
def get_courses(
    keyword: Optional[str] = Query(None),
    min_fee: Optional[int] = Query(None),
    max_fee: Optional[int] = Query(None)
):
    result = []
    for c in courses:
        match_found = True
        if keyword:
            if keyword.lower() not in c["name"].lower() and keyword.lower() not in c["code"].lower():
                match_found = False
        if min_fee is not None and c["fee"] < min_fee:
            match_found = False
        if max_fee is not None and c["fee"] > max_fee:
            match_found = False
        if match_found:
            result.append(c)
    return result

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
    raise HTTPException(status_code=404, detail="Course not found")

@app.put("/courses/{course_id}")
def update_course(course_id: int, course: Course):
    for idx in range(len(courses)):
        if courses[idx]["id"] == course_id:
            for c in courses:
                if c["code"] == course.code and c["id"] != course_id:
                    raise HTTPException(status_code=400, detail="Course code already exists")

            if course.name.strip() == "":
                raise HTTPException(status_code=400, detail="Course name cannot be empty")
            if course.duration <= 0:
                raise HTTPException(status_code=400, detail="Duration must be greater than 0")
            if course.fee < 0:
                raise HTTPException(status_code=400, detail="Fee must be >= 0")

            courses[idx] = {"id": course_id, **course.dict()}
            return courses[idx]
    raise HTTPException(status_code=404, detail="Course not found")

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for idx in range(len(courses)):
        if courses[idx]["id"] == course_id:
            deleted = courses.pop(idx)
            return {"message": "Course deleted", "course": deleted}
    raise HTTPException(status_code=404, detail="Course not found")
