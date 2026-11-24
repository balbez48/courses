from db.Database import Database

from .enrollment.repository import LoggingEnrollmentRepository, AuditRepository
from .enrollment.service import EnrollmentService
from .enrollment.postgres import Record as EnrollmentRecord

from .enrollment.clients.course_client import CourseAdapter
from .enrollment.clients.user_client import UserAdapter


def build_enrollment_service(conn, user_id: int) -> EnrollmentService:
    repo = LoggingEnrollmentRepository(EnrollmentRecord(conn), AuditRepository(conn))
    course_client = CourseAdapter('http://course_service:8000')
    user_client = UserAdapter('http://user_service:8000')
    return EnrollmentService(repo, course_client, user_client)