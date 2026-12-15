from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    name: str
    email: str
    role: str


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