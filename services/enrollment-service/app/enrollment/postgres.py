from .repository import EnrollmentRepository
from .models import Enrollment
from psycopg2 import Error

class AlreadyEnrolled(Exception): pass
class NoFreeSeats(Exception): pass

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

    def enroll_if_free(self, e, max_capacity: int):
        cur = self._conn.cursor()
        try:
            # блокируем по курсу: параллельные записи на него встают в очередь
            cur.execute("SELECT pg_advisory_xact_lock(%s)", (e.course_id,))

            cur.execute(
                "SELECT 1 FROM enrollments WHERE listener_id=%s AND course_id=%s AND status <> 'CANCELLED'",
                (e.listener_id, e.course_id),
            )
            if cur.fetchone():
                raise AlreadyEnrolled("Вы уже записаны на этот курс")

            cur.execute(
                "SELECT COUNT(*) FROM enrollments WHERE course_id=%s AND status <> 'CANCELLED'",
                (e.course_id,),
            )
            if cur.fetchone()[0] >= max_capacity:
                raise NoFreeSeats("Нет свободных мест")

            cur.execute(
                """
                INSERT INTO enrollments (listener_id, course_id, enrollment_date, status)
                VALUES (%s, %s, %s, %s) RETURNING id
                """,
                (e.listener_id, e.course_id, e.enrollment_date, e.status),
            )
            new_id = cur.fetchone()[0]
            self._conn.commit()
            return {"id": new_id, "course_id": e.course_id, "listener_id": e.listener_id}
        except Exception:
            self._conn.rollback()
            raise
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

    def get_stats(self) -> list[dict]:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT course_id, COUNT(*) AS enrolled
                FROM enrollments
                WHERE status <> 'CANCELLED'
                GROUP BY course_id
                """
            )
            return [
                {"course_id": row[0], "enrolled": row[1]}
                for row in cur.fetchall()
            ]
        except Error:
            self._conn.rollback()
            raise
        finally:
            cur.close()