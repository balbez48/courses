class LessonProgress:
    def __init__(self, 
                 id: int | None = None, 
                 enrollment_id: int | None = None, 
                 lesson_id: int | None = None, 
                 completed_at: str | None = None):
        self.id = id
        self.enrollment_id = enrollment_id
        self.lesson_id = lesson_id
        self.completed_at = completed_at

    def __repr__(self):
        return f"<BuilderLessonProgress id={self.id} enrollment_id={self.enrollment_id} lesson_id='{self.lesson_id}'>"


class BuilderLessonProgress:
    def __init__(self):
        self._lesson_complete = BuilderLessonProgress()

    def set_form_data(self, enrollment_id: int, lesson_id: int):
        self._lesson_complete.enrollment_id = enrollment_id
        self._lesson_complete.lesson_id = lesson_id

    def reset(self):
        self._lesson = BuilderLessonProgress()

        return self._lesson_complete

    def build(self) -> BuilderLessonProgress:
        if not self._lesson_complete.enrollment_id:
            raise ValueError("enrollment_id is a required field.")
        if not self._lesson_complete.lesson_id:
            raise ValueError("lesson_id is a required field.")
        cur_record = self._lesson_complete
        self.reset()

        return cur_record