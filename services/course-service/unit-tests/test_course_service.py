"""
Unit-тесты CourseService (app/course/service.py).

CourseService — тонкая прослойка: сам ничего не считает, а передаёт вызовы
фасаду (создание/удаление) или репозиторию (чтение/редактирование).
Поэтому проверяем две вещи:
  1. вызван правильный метод с правильными аргументами;
  2. результат возвращается как есть, а ошибки не теряются.

Фасад и репозиторий заменены автомоками (create_autospec): они повторяют
сигнатуры настоящих классов, так что опечатка в имени метода сразу упадёт.
"""
from unittest.mock import create_autospec

import pytest

from app.course.enrollment_client import EnrollmentServiceError
from app.course.facade import CourseCreateData, CourseManagementFacade
from app.course.models import Course
from app.course.repository import CourseRepository
from app.course.service import CourseService


# Фейковый фасад: настоящая БД и сеть не нужны
@pytest.fixture
def facade():
    return create_autospec(CourseManagementFacade, instance=True)


# Фейковый репозиторий курсов
@pytest.fixture
def repo():
    return create_autospec(CourseRepository, instance=True)


# Сервис под тестом, собранный из фейкового фасада и репозитория
@pytest.fixture
def service(facade, repo):
    return CourseService(facade, repo)


# ---------- add_course ----------

# add_course отдаёт данные фасаду и возвращает его ответ без изменений
def test_add_course_delegates_to_facade(service, facade, repo):
    data = CourseCreateData(name="Python", hours=40, creator="Ivanov", max_capacity=20)
    facade.create_full_course.return_value = {"course_id": 1, "status": "created", "lessons_count": 0}

    result = service.add_course(data)

    facade.create_full_course.assert_called_once_with(data)
    assert result == {"course_id": 1, "status": "created", "lessons_count": 0}
    repo.add_record.assert_not_called()  # создание идёт через фасад, а не напрямую


# ---------- get_all_courses / get_popular_courses ----------

# get_all_courses возвращает список курсов из репозитория
def test_get_all_courses_returns_repo_list(service, repo):
    repo.get_courses.return_value = [{"id": 1}, {"id": 2}]

    assert service.get_all_courses() == [{"id": 1}, {"id": 2}]
    repo.get_courses.assert_called_once_with()


# Если курсов нет, возвращается пустой список, а не ошибка
def test_get_all_courses_empty(service, repo):
    repo.get_courses.return_value = []

    assert service.get_all_courses() == []


# get_popular_courses берёт данные из courses_filled, а не из общего списка
def test_get_popular_courses_uses_courses_filled(service, repo):
    repo.courses_filled.return_value = [{"id": 3, "max_capacity": 50}]

    assert service.get_popular_courses() == [{"id": 3, "max_capacity": 50}]
    repo.courses_filled.assert_called_once_with()
    repo.get_courses.assert_not_called()  # популярные — отдельный запрос, не общий список


# ---------- edit_course ----------

# edit_course передаёт id и данные в репозиторий и возвращает обновлённый курс
def test_edit_course_passes_id_and_data_to_repo(service, repo):
    updated = Course(id=5, name_course="New", hours=10, creator="Ivanov", max_capacity=15)
    repo.edit_record.return_value = updated

    result = service.edit_course(5, {"name_course": "New"})

    repo.edit_record.assert_called_once_with(5, {"name_course": "New"})
    assert result is updated


# Если курса нет, LookupError из репозитория не глотается, а уходит наверх
def test_edit_course_propagates_lookup_error(service, repo):
    repo.edit_record.side_effect = LookupError("not found")

    with pytest.raises(LookupError):
        service.edit_course(999, {"hours": 1})


# ---------- remove_course ----------

# Удаление идёт через фасад (он проверяет активные записи), а не напрямую в репозиторий
def test_remove_course_goes_through_facade(service, facade, repo):
    facade.delete_course_safely.return_value = True

    assert service.remove_course(7) is True

    facade.delete_course_safely.assert_called_once_with(7)
    repo.remove_record.assert_not_called()  # напрямую в репозиторий нельзя: фасад проверяет записи


# Курс с активными слушателями: фасад кидает ValueError, сервис его не скрывает
def test_remove_course_propagates_business_rule_error(service, facade):
    facade.delete_course_safely.side_effect = ValueError("active listeners")

    with pytest.raises(ValueError):
        service.remove_course(7)


# Сервис записей недоступен: ошибка уходит наверх (api превратит её в 503)
def test_remove_course_propagates_enrollment_service_error(service, facade):
    facade.delete_course_safely.side_effect = EnrollmentServiceError("down")

    with pytest.raises(EnrollmentServiceError):
        service.remove_course(7)


# ---------- get_course_details ----------

# get_course_details превращает объект Course в обычный dict со всеми полями
def test_get_course_details_returns_plain_dict(service, repo):
    repo.course_details.return_value = Course(
        id=1, name_course="Python", description="Basics", hours=40, creator="Ivanov", max_capacity=20
    )

    result = service.get_course_details(1)

    repo.course_details.assert_called_once_with(1)
    assert result == {
        "id": 1,
        "name_course": "Python",
        "description": "Basics",
        "hours": 40,
        "creator": "Ivanov",
        "max_capacity": 20,
    }
    assert type(result) is dict  # обычный dict, чтобы FastAPI смог превратить его в JSON


# Если курс не найден, LookupError доходит до api (там он станет 404)
def test_get_course_details_propagates_lookup_error(service, repo):
    repo.course_details.side_effect = LookupError("not found")

    with pytest.raises(LookupError):
        service.get_course_details(999)