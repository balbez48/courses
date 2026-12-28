import os

import jwt
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from db.Database import Database
from app.course.service import CourseService
from app.course.schemas import LessonData, CourseCreateData
from app.course.enrollment_client import EnrollmentServiceError
from app.container import build_course_service

app = FastAPI()
db = Database()

SECRET = os.environ["JWT_SECRET"]
bearer = HTTPBearer(auto_error=False)


@app.exception_handler(LookupError)
def not_found_handler(request: Request, exc: LookupError):
    return JSONResponse(status_code=404, content={"detail": str(exc) or "Не найдено"})


@app.exception_handler(EnrollmentServiceError)
def enrollment_down_handler(request: Request, exc: EnrollmentServiceError):
    return JSONResponse(status_code=503, content={"detail": "Сервис записей недоступен"})


def get_current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if creds is None:
        raise HTTPException(401, "Нет токена")
    try:
        return jwt.decode(creds.credentials, SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Неверный токен")


def require_role(*roles):
    def checker(user: dict = Depends(get_current_user)):
        if user["role"] not in roles:
            raise HTTPException(403, "Доступ запрещён")
        return user
    return checker


def get_token(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if creds is None:
        raise HTTPException(401, "Нет токена")
    return creds.credentials


def get_service(user: dict = Depends(get_current_user),
                token: str = Depends(get_token)):
    conn = db._pool.getconn()
    try:
        yield build_course_service(conn, user_id=int(user["sub"]), token=token)
    finally:
        db._pool.putconn(conn)


# --- любой авторизованный ---
@app.get("/courses")
def info_course(service: CourseService = Depends(get_service)):
    return service.get_courses_all()


@app.get("/course/{course_id}")
def course_details(course_id: int, service: CourseService = Depends(get_service)):
    return service.get_course_details(course_id)


@app.get("/course/popularity")
def courses_popularity(service: CourseService = Depends(get_service)):
    return service.get_courses_popularity()


# --- TEACHER, ADMIN ---
@app.post("/course/create")
def create_course(data: CourseCreateData,
                  user=Depends(require_role("TEACHER", "ADMIN")),
                  service: CourseService = Depends(get_service)):
    return service.add_course(data)


@app.patch("/course/update/{course_id}")
def edit_course(course_id: int, data: CourseCreateData,
                user=Depends(require_role("TEACHER", "ADMIN")),
                service: CourseService = Depends(get_service)):
    return service.change_course(course_id, data)


@app.delete("/course/delete/{course_id}")
def remove_course(course_id: int,
                  user=Depends(require_role("TEACHER", "ADMIN")),
                  service: CourseService = Depends(get_service)):
    return service.remove_course(course_id)



@app.post("/course/add-lesson/{course_id}")
def add_lesson(course_id: int, data: LessonData, user=Depends(require_role("TEACHER", "ADMIN")),
                  service: CourseService = Depends(get_service)):
    return service.add_lesson_in_course(course_id, data)


@app.post("/course/add-lesson/{course_id}")
def add_lesson(course_id: int, data: LessonData, user=Depends(require_role("TEACHER", "ADMIN")),
                  service: CourseService = Depends(get_service)):
    return service.add_lesson_in_course(course_id, data)

@app.get("/course/lessons/{course_id}")
def get_lessons(course_id: int, service: CourseService = Depends(get_service)):
    return service.get_lessons(course_id)



# @app.post("/lessons/{lesson_id}/complete")
# def complete_lesson(lesson_id: int,
#                     user=Depends(require_role("STUDENT")),
#                     service: EnrollmentService = Depends(get_service)):
#     return service.complete_lesson(int(user["sub"]), lesson_id)
# Отправить запрос в enrollment-service