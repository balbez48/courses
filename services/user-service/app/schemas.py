from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserCreateData(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    role: Literal["STUDENT", "TEACHER", "ADMIN"] = "STUDENT"