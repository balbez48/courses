import os

import jwt
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from db.Database import Database
from app.enrollment.service import EnrollmentService
from app.enrollment.clients.course_client import CourseNotFoundError
from app.enrollment.clients.user_client import UserServiceError
from app.enrollment.postgres import AlreadyEnrolled, NoFreeSeats
from app.container import build_enrollment_service

app = FastAPI()
db = Database()

SECRET = os.environ["JWT_SECRET"]
bearer = HTTPBearer(auto_error=False)

@app.exception_handler(AlreadyEnrolled)
def already_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(NoFreeSeats)
def full_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(LookupError)
def not_found_handler(request: Request, exc: LookupError):
    return JSONResponse(status_code=404, content={"detail": str(exc) or "Не найдено"})


@app.exception_handler(CourseNotFoundError)
def course_not_found_handler(request: Request, exc: CourseNotFoundError):
    return JSONResponse(status_code=404, content={"detail": "Курс не найден"})


@app.exception_handler(UserServiceError)
def user_down_handler(request: Request, exc: UserServiceError):
    return JSONResponse(status_code=503, content={"detail": "Сервис пользователей недоступен"})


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


def resolve_listener(user: dict, listener_id: int | None) -> int:
    """STUDENT всегда действует от своего имени. TEACHER и ADMIN могут указать другого."""
    own_id = int(user["sub"])
    if listener_id is None or listener_id == own_id:
        return own_id
    if user["role"] not in ("TEACHER", "ADMIN"):
        raise HTTPException(403, "Доступ запрещён")
    return listener_id


def get_token(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if creds is None:
        raise HTTPException(401, "Нет токена")
    return creds.credentials


def get_service(user: dict = Depends(get_current_user),
                token: str = Depends(get_token)):
    conn = db._pool.getconn()
    try:
        yield build_enrollment_service(conn, user_id=int(user["sub"]), token=token)
    finally:
        db._pool.putconn(conn)


# --- служебные данные для course-service (любой авторизованный) ---
@app.get("/enrollments/active-count")
def active_count(course_id: int,
                 user: dict = Depends(get_current_user),
                 service: EnrollmentService = Depends(get_service)):
    return {"count": service.get_listeners_by_course(course_id)}

# Для курсов, чтобы отобразить популярность курсов
@app.get("/enrollments/stats")
def stats(user: dict = Depends(get_current_user),
          service: EnrollmentService = Depends(get_service)):
    return service.get_stats()   # [{"course_id": 1, "enrolled": 12}, ...] 

# Данные в нужной форме для фронта 
@app.get("/enrollments/full-stats")
def stats(user: dict = Depends(get_current_user),
          service: EnrollmentService = Depends(get_service)):
    return service.get_fullstats()


# --- запись и отмена ---
@app.post("/enrollments/{course_id}")
def enroll(course_id: int, listener_id: int | None = None,
           user: dict = Depends(get_current_user),
           service: EnrollmentService = Depends(get_service)):
    return service.enroll_listener(resolve_listener(user, listener_id), course_id)


@app.delete("/enrollments/{course_id}")
def unenroll(course_id: int, listener_id: int | None = None,
             user: dict = Depends(get_current_user),
             service: EnrollmentService = Depends(get_service)):
    return service.unenroll_listener(resolve_listener(user, listener_id), course_id)


# --- мои курсы ---
@app.get("/enrollments/my")
def my_courses(user: dict = Depends(get_current_user),
               service: EnrollmentService = Depends(get_service)):
    return service.get_courses_for_listener(int(user["sub"]))


@app.get("/enrollments/listener/{listener_id}")
def courses_of_listener(listener_id: int,
                        user=Depends(require_role("TEACHER", "ADMIN")),
                        service: EnrollmentService = Depends(get_service)):
    return service.get_courses_for_listener(listener_id)


# --- ADMIN ---
@app.get("/enrollments/journal")
def check_journal(user=Depends(require_role("ADMIN")),
                  service: EnrollmentService = Depends(get_service)):
    return service.check_journal()