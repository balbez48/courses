from pydantic import BaseModel, EmailStr, Field


class UserCreateData(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=64)


class LoginData(BaseModel):
    email: str
    password: str
    

class UserUpdateData(BaseModel):
    name: str | None = None
    email: str | None = None