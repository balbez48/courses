"""
Unit-тесты EnrollmentService (app/enrollment/service.py).

Здесь есть настоящая бизнес-логика, поэтому тесты содержательнее, чем у course-service:
  - enroll_listener: проверка существования курса и свободных мест перед записью;
  - unenroll_listener: отписка = смена статуса записи на CANCELLED;
  - остальные методы просто делегируют вызов репозиторию.

Репозиторий, журнал и клиент course-service заменены автомоками (create_autospec):
они повторяют сигнатуры настоящих классов, база и сеть не нужны.
"""
from unittest.mock import create_autospec

import pytest

from app.enrollment.clients.course_client import CourseClient, CourseNotFoundError, CourseServiceError
from app.enrollment.clients.user_client import UserClient
from app.enrollment.models import Enrollment
from app.enrollment.postgres import AuditRepository
from app.enrollment.repository import EnrollmentRepository
from app.enrollment.service import EnrollmentService


# Фейковый репозиторий записей
@pytest.fixture
def repo():
    return create_autospec(EnrollmentRepository, instance=True)


# Фейковый журнал действий (audit_logs)
@pytest.fixture
def log_repo():
    return create_autospec(AuditRepository, instance=True)


# Фейковый клиент course-service (вместо HTTP-запросов)
@pytest.fixture
def course_client():
    return create_autospec(CourseClient, instance=True)


# Фейковый клиент user-service (в этих тестах не используется, сервису нужен для конструктора)
@pytest.fixture
def user_client():
    return create_autospec(UserClient, instance=True)


# Сервис под тестом, собранный из фейков
@pytest.fixture
def service(repo, log_repo, course_client, user_client):
    return EnrollmentService(repo, log_repo, course_client, user_client)


# Готовая ситуация «курс существует, вместимость 10, занято 3 места»
@pytest.fixture
def open_course(course_client, repo):
    course_client.check_course.return_value = 7  # id найденного курса
    course_client.get_max_capacity.return_value = 10
    repo.get_listeners_by_course.return_value = 3


# ---------- check_journal ----------

# check_journal возвращает все записи журнала из репозитория логов
def test_check_journal_returns_all_log_records(service, log_repo):
    log_repo.get_all_records.return_value = [(1, 1, "CREATE", "ENROLLMENT", 5)]

    assert service.check_journal() == [(1, 1, "CREATE", "ENROLLMENT", 5)]
    log_repo.get_all_records.assert_called_once_with()


# ---------- enroll_listener: успешная запись ----------

# Успешная запись: в репозиторий уходит Enrollment со статусом ENROLLED, возвращается его ответ
def test_enroll_listener_saves_enrolled_record(service, repo, open_course):
    saved = Enrollment(id=1, listener_id=5, course_id=7, status="ENROLLED")
    repo.add_record.return_value = saved

    result = service.enroll_listener(5, 7)

    new_record = repo.add_record.call_args.args[0]
    assert (new_record.listener_id, new_record.course_id) == (5, 7)
    assert new_record.status == "ENROLLED"
    assert new_record.finish_date is None  # курс только начат, даты окончания нет
    assert result is saved


# Проверка идёт в нужном порядке: сначала существование курса, потом вместимость, потом подсчёт мест
def test_enroll_listener_asks_course_client_and_repo_about_the_right_course(
        service, repo, course_client, open_course):
    service.enroll_listener(5, 7)

    course_client.check_course.assert_called_once_with(7)
    course_client.get_max_capacity.assert_called_once_with(7)
    repo.get_listeners_by_course.assert_called_once_with(7)


# Граница вместимости: свободно ровно одно место (9 из 10), запись проходит
def test_enroll_listener_allowed_when_one_place_left(service, repo, open_course):
    repo.get_listeners_by_course.return_value = 9

    service.enroll_listener(5, 7)

    repo.add_record.assert_called_once()


# ---------- enroll_listener: отказы ----------

# Курс не найден (клиент вернул None): ValueError, остальные проверки и запись не выполняются
def test_enroll_listener_course_does_not_exist(service, repo, course_client):
    course_client.check_course.return_value = None

    with pytest.raises(ValueError, match="does not exist"):
        service.enroll_listener(5, 7)

    course_client.get_max_capacity.assert_not_called()
    repo.add_record.assert_not_called()


# Все места заняты (10 из 10): ValueError, запись не создаётся
def test_enroll_listener_course_is_full(service, repo, open_course):
    repo.get_listeners_by_course.return_value = 10

    with pytest.raises(ValueError, match="maximum capacity"):
        service.enroll_listener(5, 7)

    repo.add_record.assert_not_called()


# Занято больше мест, чем вместимость (например, вместимость уменьшили): тоже отказ
def test_enroll_listener_course_is_overfilled(service, repo, open_course):
    repo.get_listeners_by_course.return_value = 15

    with pytest.raises(ValueError, match="maximum capacity"):
        service.enroll_listener(5, 7)

    repo.add_record.assert_not_called()


# course-service вернул «курс не найден» (404): ошибка уходит наверх, api превратит её в 404
def test_enroll_listener_propagates_course_not_found(service, repo, course_client):
    course_client.check_course.side_effect = CourseNotFoundError("404")

    with pytest.raises(CourseNotFoundError):
        service.enroll_listener(5, 7)

    repo.add_record.assert_not_called()


# course-service недоступен: ошибка не скрывается и запись не создаётся
def test_enroll_listener_propagates_course_service_error(service, repo, course_client):
    course_client.check_course.side_effect = CourseServiceError("down")

    with pytest.raises(CourseServiceError):
        service.enroll_listener(5, 7)

    repo.add_record.assert_not_called()


# ---------- get_listeners_by_course / get_courses_for_listener ----------

# get_listeners_by_course возвращает то, что вернул репозиторий (сейчас это число слушателей)
def test_get_listeners_by_course_delegates_to_repo(service, repo):
    repo.get_listeners_by_course.return_value = 4

    assert service.get_listeners_by_course(7) == 4
    repo.get_listeners_by_course.assert_called_once_with(7)


# get_courses_for_listener возвращает записи слушателя из репозитория
def test_get_courses_for_listener_delegates_to_repo(service, repo):
    records = [Enrollment(id=1, listener_id=5, course_id=7, status="ENROLLED")]
    repo.get_enrollments_by_listener.return_value = records

    assert service.get_courses_for_listener(5) == records
    repo.get_enrollments_by_listener.assert_called_once_with(5)


# У слушателя нет записей: возвращается пустой список
def test_get_courses_for_listener_empty(service, repo):
    repo.get_enrollments_by_listener.return_value = []

    assert service.get_courses_for_listener(5) == []


# ---------- unenroll_listener ----------

# Отписка не удаляет запись, а меняет её статус на CANCELLED (по id найденной записи)
def test_unenroll_listener_sets_status_cancelled(service, repo):
    repo.get_enrollment.return_value = Enrollment(id=42, listener_id=5, course_id=7, status="ENROLLED")
    cancelled = Enrollment(id=42, listener_id=5, course_id=7, status="CANCELLED")
    repo.edit_record.return_value = cancelled

    result = service.unenroll_listener(5, 7)

    repo.get_enrollment.assert_called_once_with(5, 7)
    repo.edit_record.assert_called_once_with(42, {"status": "CANCELLED"})
    assert result is cancelled


# Слушатель не записан на курс: ValueError, ничего не меняется
def test_unenroll_listener_not_enrolled(service, repo):
    repo.get_enrollment.return_value = None

    with pytest.raises(ValueError, match="is not enrolled"):
        service.unenroll_listener(5, 7)

    repo.edit_record.assert_not_called()
