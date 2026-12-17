from .models import LessonProgress
from .repository import LessonProgressRepository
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
                INSERT INTO audit_logs (user_id, action_type,entity_name, entity_id)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, action_type,entity_name, entity_id)
            )
            self._conn.commit()
        finally:
            cur.close()

class Record(LessonProgressRepository): 
    def __init__(self, connect):
        self._conn = connect

    def add_record(self, lesson: LessonProgress) -> LessonProgress:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO lesson_progres (enrollment_id, lesson_id)
                VALUES (%s, %s, %s)
                RETURNING lesson_id
                """,
                (lesson.enrollment_id, lesson.lesson_id,),
            )
            lesson.id = cur.fetchone()[0]
            self._conn.commit()
            return lesson
        
        except Error as e:
            self._conn.rollback()
            raise

        finally:
            cur.close()
    
    def remove_record(self, lesson_id) -> bool:
        cur = self._conn.cursor()
        try: 
            cur.execute(
                """
                DELETE FROM lesson_progres WHERE lesson_id = %s
                """,
                (lesson_id,),
            )

            cur_rows = cur.rowcount
            self._conn.commit()
            return cur_rows > 0
        
        except Error as e:
            self._conn.rollback()
            print(f"Ошибка удаления lesson_id={lesson_id}: {e}")
            return False
        
        finally:
            cur.close()
