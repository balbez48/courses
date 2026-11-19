from fastapi import FastAPI, Depends, Header
from db.Database import Database
from .enrollment.service import EnrollmentService
from app.container import build_enrollment_service 

app = FastAPI()
db = Database()

def get_service(x_user_id: int = Header(...)):
    conn = db._pool.getconn()
    try:
        yield build_enrollment_service(conn)
    finally:
        db._pool.putconn(conn)


# Эндпоинты для Courses
@app.get('/enrollments/active-count')
def active_count(service: EnrollmentService = Depends(get_service)):
    return {"count": service.get_listeners_by_course().len()}

# Эндпоинты для Users

# Эндпоинты для фронта 
@app.post('/enrollment/enroll/{listener_id}')
def enroll_listener(listener_id: int, course_id: int, service: EnrollmentService = Depends(get_service)):
    return service.enroll_listener(listener_id, course_id)