from fastapi import FastAPI, Depends, Header, HTTPException
from db.Database import Database
from app.service import UserService
from app.schemas import UserCreateData
from container import build_user_service

app = FastAPI()
db = Database()

def get_service():
    conn = db._pool.getconn()
    try:
        yield build_user_service(conn, user_id=1)
    finally:
        db._pool.putconn(conn)

@app.get('/user/journal')
def check_journal(service: UserService = Depends(get_service)):
    return service.check_journal()

@app.post("/user/create")
def create_user(user_data: UserCreateData, service: UserService = Depends(get_service)):
    return service.create_user(user_data)

@app.get("/user/{user_id}")
def get_user_by_id(user_id: int, service: UserService = Depends(get_service)):
    return service.get_user_by_id(user_id)

@app.get("/user/{email}")
def get_user_by_email(email: str, service: UserService = Depends(get_service)):
    return service.get_user_by_email(email)

@app.put("/user/{user_id}")
def update_user(user_id: int, name: str | None = None, email: str | None = None, role: str | None = None, service: UserService = Depends(get_service)):
    return service.update_user(user_id, name, email, role)

@app.delete("/user/{user_id}")
def delete_user(user_id: int, service: UserService = Depends(get_service)):
    return service.delete_user(user_id)

