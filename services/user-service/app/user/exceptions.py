
class UserNotFound(Exception):
    """Пользователь не найден -> 404"""


class EmailAlreadyExists(Exception):
    """Email уже занят -> 409"""