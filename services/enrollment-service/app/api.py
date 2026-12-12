from fastapi import FastAPI, Depends, Header, HTTPException
from db.Database import Database
from .enrollment.service import EnrollmentService
from .enrollment.clients.course_client import CourseNotFoundError
from app.container import build_enrollment_service 

app = FastAPI()
db = Database()

def get_service():
    conn = db._pool.getconn()
    try:
        yield build_enrollment_service(conn, user_id=1)  # Передаем user_id=1 для тестирования
    finally:
        db._pool.putconn(conn)


# Эндпоинты для Courses
@app.get('/enrollments/active-count')
def active_count(course_id: int, service: EnrollmentService = Depends(get_service)):
    return {"count": service.get_listeners_by_course(course_id).len()}




@app.post('/enrollment/enroll/{listener_id}-{course_id}')
def enroll_listener(listener_id: int, course_id: int, service: EnrollmentService = Depends(get_service)):
    try:
        return service.enroll_listener(listener_id, course_id)
    except CourseNotFoundError:
        raise HTTPException(status_code=404, detail="Курс не найден")

@app.get('/enrollment/courses/{listener_id}')
def get_courses_for_listener(listener_id: int, service: EnrollmentService = Depends(get_service)):
    return service.get_courses_for_listener(listener_id)


@app.put('/enrollment/unenroll/{listener_id}-{course_id}')
def unenroll_listener(listener_id: int, course_id: int, service: EnrollmentService = Depends(get_service)):
    return service.unenroll_listener(listener_id, course_id)


@app.get('/enrollment/journal')
def check_journal(service: EnrollmentService = Depends(get_service)):
    return service.check_journal()