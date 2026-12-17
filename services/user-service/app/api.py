import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from db.Database import Database
from app.user.service import UserService
from app.user.schemas import UserCreateData, LoginData, UserUpdateData, UserOut
from app.user.exceptions import UserNotFound, EmailAlreadyExists
from app.container import build_user_service

app = FastAPI()
db = Database()

SECRET = os.environ["JWT_SECRET"]
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
bearer = HTTPBearer(auto_error=False)


# --- обработчики ошибок: исключение -> HTTP-код ---
@app.exception_handler(UserNotFound)
def user_not_found_handler(request: Request, exc: UserNotFound):
    return JSONResponse(status_code=404, content={"detail": str(exc) or "Пользователь не найден"})


@app.exception_handler(EmailAlreadyExists)
def email_exists_handler(request: Request, exc: EmailAlreadyExists):
    return JSONResponse(status_code=409, content={"detail": str(exc) or "Email уже занят"})


@app.exception_handler(ValueError)   # ошибки валидации из BuilderUser.build()
def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


# --- токены и права ---
def create_access_token(user_id: int, role: str) -> str:
    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET, algorithm="HS256")


def get_current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if creds is None:
        raise HTTPException(401, "Нет токена")
    try:
        return jwt.decode(creds.credentials, SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Неверный токен")


def require_role(*roles):
    def checker(user: dict = Depends(get_current_user)):
        if user["role"] not in roles:
            raise HTTPException(403, "Доступ запрещён")
        return user
    return checker


def ensure_owner_or_admin(user: dict, user_id: int):
    if user["role"] != "ADMIN" and int(user["sub"]) != user_id:
        raise HTTPException(403, "Доступ запрещён")


def get_service(user: dict = Depends(get_current_user)):
    conn = db._pool.getconn()
    try:
        yield build_user_service(conn, user_id=int(user["sub"]))
    finally:
        db._pool.putconn(conn)


def get_public_service():   # для регистрации и входа, без токена
    conn = db._pool.getconn()
    try:
        yield build_user_service(conn, user_id=None)
    finally:
        db._pool.putconn(conn)


# --- открытые ---
@app.post("/user/create", response_model=UserOut)
def create_user(user_data: UserCreateData,
                service: UserService = Depends(get_public_service)):
    return service.create_user(user_data)   # роль внутри всегда STUDENT


@app.post("/user/login")
def login(data: LoginData, service: UserService = Depends(get_public_service)):
    user = service.authenticate(data.email.strip().lower(), data.password)
    if user is None:
        raise HTTPException(401, "Неверный email или пароль")
    return {"token": create_access_token(user.user_id, user.role), "role": user.role}


# --- ADMIN ---
@app.get("/user/journal")
def check_journal(user=Depends(require_role("ADMIN")),
                  service: UserService = Depends(get_service)):
    return service.check_journal()


@app.patch("/user/{user_id}/role")
def change_role(user_id: int, role: str,
                user=Depends(require_role("ADMIN")),
                service: UserService = Depends(get_service)):
    if role not in ("STUDENT", "TEACHER", "ADMIN"):
        raise HTTPException(400, "Неизвестная роль")
    return service.change_role(user_id, role)   # UserNotFound -> 404


@app.delete("/user/{user_id}")
def delete_user(user_id: int,
                user=Depends(require_role("ADMIN")),
                service: UserService = Depends(get_service)):
    return service.delete_user(user_id)         # UserNotFound -> 404


# --- TEACHER, ADMIN ---
@app.get("/user/user-list", response_model=list[UserOut])
def get_user_list(user=Depends(require_role("TEACHER", "ADMIN")),
                  service: UserService = Depends(get_service)):
    return service.get_user_list()


@app.get("/user", response_model=UserOut)
def get_user_by_email(email: str,
                      user=Depends(require_role("TEACHER", "ADMIN")),
                      service: UserService = Depends(get_service)):
    found = service.get_user_by_email(email.strip().lower())
    if found is None:
        raise UserNotFound(f"Пользователь с email {email} не найден")
    return found


# --- любой авторизованный: свой профиль ---
@app.get("/user/me", response_model=UserOut)
def get_me(user: dict = Depends(get_current_user),
           service: UserService = Depends(get_service)):
    found = service.get_user_by_id(int(user["sub"]))
    if found is None:
        raise UserNotFound()
    return found


# --- по id: только ADMIN ---
@app.get("/user/{user_id}", response_model=UserOut)
def get_user_by_id(user_id: int,
                   user=Depends(require_role("ADMIN")),
                   service: UserService = Depends(get_service)):
    found = service.get_user_by_id(user_id)
    if found is None:
        raise UserNotFound(f"Пользователь с id={user_id} не найден")
    return found


# --- владелец или ADMIN ---
@app.patch("/user/{user_id}")
def update_user(user_id: int, data: UserUpdateData,
                user: dict = Depends(get_current_user),
                service: UserService = Depends(get_service)):
    ensure_owner_or_admin(user, user_id)
    return service.update_user(user_id, data)   # UserNotFound -> 404, EmailAlreadyExists -> 409