from abc import abstractmethod, ABC
import requests


class EnrollmentServiceError(Exception):
    """enrollment-service недоступен или вернул неверный ответ."""

class EnrollmentNotFoundError(EnrollmentServiceError):
    """Запрошенный курс не найден в course-service."""


class EnrollmentClient(ABC):
    @abstractmethod
    def get_active_count(self, course_id: int) -> int:
        """Количество активных записей на одном курсе"""

    @abstractmethod
    def get_active_counts(self) -> dict[int, int]:
        """Количество активных записей по каждому курсу: {course_id: enrolled}"""


class EnrollmentAdapter(EnrollmentClient):
    def __init__(self, base_url: str, token: str, timeout: float = 3.0):
        self._url = base_url.rstrip('/')
        self._token = token
        self._timeout = timeout

    def _get(self, path: str, params: dict | None = None):
        try:
            resp = requests.get(
                f"{self._url}{path}",
                params=params,
                timeout=self._timeout,
                headers={"Authorization": f"Bearer {self._token}"},
            )
            if resp.status_code == 404:
                raise EnrollmentNotFoundError(path)
            resp.raise_for_status()
            return resp.json()
        except EnrollmentNotFoundError:
            raise
        except (requests.RequestException, ValueError) as e:
            raise EnrollmentServiceError(f"enrollment-service: {e}") from e

    def get_active_count(self, course_id: int) -> int:
        data = self._get('/enrollments/active-count', {'course_id': course_id})
        try:
            return int(data['count'])
        except (KeyError, TypeError, ValueError) as e:
            raise EnrollmentServiceError(f'Неверный формат ответа: {data!r}') from e

    def get_active_counts(self) -> dict[int, int]:
        data = self._get('/enrollments/stats')
        try:
            return {int(r['course_id']): int(r['enrolled']) for r in data}
        except (KeyError, TypeError, ValueError) as e:
            raise EnrollmentServiceError(f'Неверный формат ответа: {data!r}') from e

    

        