from db.Database import Database
from .enrollment.service import EnrollmentService
from .enrollment.repository import EnrollmentRepository
from .enrollment.clients.course_client import CourseAdapter
from .enrollment.clients.user_client import UserAdapter


def build_enrollment_service(conn) -> EnrollmentService:
    repo = EnrollmentRepository(conn)
    course_client = CourseAdapter('http://course_service:8000')
    user_client = UserAdapter('http://user_service:8000')
    return EnrollmentService(repo, course_client, user_client)