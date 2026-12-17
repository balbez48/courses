from .repository import EnrollmentRepository
from .models import Enrollment
from psycopg2 import Error

class AuditRepository:
    def __init__(self, conn):
        self._conn = conn

    def log_action(self,
                   user_id: int, 
                   action_type: str,
                   entity_name: str, 
                   entity_id: int):
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO audit_logs (user_id, action_type, entity_name, entity_id)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, action_type,entity_name, entity_id)
            )
            self._conn.commit()
        finally:
            cur.close()  

    def get_all_records(self) -> list:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT * FROM audit_logs
                """
            )
            rows = cur.fetchall()
            return rows
        finally:
            cur.close()

class Record(EnrollmentRepository): 
    def __init__(self, connect):
        self._conn = connect


    def get_enrollments_by_listener(self, listener_id: int) -> list[Enrollment]:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT * FROM enrollments WHERE listener_id = %s
                """,
                (listener_id,)
            )
            rows = cur.fetchall()
            enrollments = [Enrollment(*row) for row in rows]
            return enrollments
        finally:
            cur.close()

    def get_enrollment(self, listener_id: int, course_id: int) -> Enrollment | None:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT * FROM enrollments WHERE listener_id = %s AND course_id = %s
                """,
                (listener_id, course_id)
            )
            row = cur.fetchone()
            if row:
                return Enrollment(*row)
            return None
        finally:
            cur.close()

    def get_listeners_by_course(self, course_id: int) -> int:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM enrollments WHERE course_id = %s AND status = 'ENROLLED'
                """,
                (course_id,)
            )
            count = cur.fetchone()[0]
            return count
        finally:
            cur.close()

    def add_record(self, record: Enrollment) -> Enrollment:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO enrollments (listener_id, course_id, status)
                VALUES (%s, %s, %s) RETURNING *
                """,
                (record.listener_id, record.course_id, record.status)
            )
            self._conn.commit()
            row = cur.fetchone()
            return Enrollment(*row)
        except Error as e:
            self._conn.rollback()
            raise e
        finally:
            cur.close()

    def edit_record(self, record_id: int, data: dict) -> Enrollment:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                UPDATE enrollments SET status = %s WHERE id = %s RETURNING *
                """,
                (data.get("status"), record_id)
            )
            self._conn.commit()
            row = cur.fetchone()
            if row:
                return Enrollment(*row)
            raise ValueError(f"Enrollment with id {record_id} not found")
        except Error as e:
            self._conn.rollback()
            raise e
        finally:
            cur.close()