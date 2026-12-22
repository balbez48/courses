from .enrollment.repository import LoggingEnrollmentRepository
from .enrollment.service import EnrollmentService

from .enrollment.postgres import Record as EnrollmentRecord
from .enrollment.postgres import AuditRepository

from .enrollment.clients.course_client import CourseAdapter
from .enrollment.clients.user_client import UserAdapter


def build_enrollment_service(conn, user_id: int, token: str) -> EnrollmentService:
    repo = LoggingEnrollmentRepository(EnrollmentRecord(conn), AuditRepository(conn))
    logging_repo = AuditRepository(conn)
    course_client = CourseAdapter('http://course_service:8000', token)
    user_client = UserAdapter('http://user_service:8000', token)
    return EnrollmentService(repo, logging_repo, course_client, user_client)