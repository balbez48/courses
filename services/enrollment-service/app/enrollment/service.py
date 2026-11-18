class EnrollmentService:
    def __init__(self, enrollment_repository):
        self.enrollment_repository = enrollment_repository

    def enroll_student(self, student_id, course_id):
        # Logic to enroll a student in a course
        enrollment = self.enrollment_repository.create_enrollment(student_id, course_id)
        return enrollment

    def get_enrollments(self, student_id):
        # Logic to retrieve all enrollments for a student
        return self.enrollment_repository.get_enrollments_by_student(student_id)

    def unenroll_student(self, student_id, course_id):
        # Logic to unenroll a student from a course
        self.enrollment_repository.delete_enrollment(student_id, course_id)