from typing import List, Optional
from pydantic import BaseModel, Field

class LessonData(BaseModel):
    order_num: int = Field(gt=1)
    title: str = Field(min_length=1, max_length=255)
    resource: Optional[str] = None
    homework: Optional[str] = None


class CourseCreateData(BaseModel):
    name_course: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    hours: int = Field(gt=0)
    creator: str = Field(min_length=1, max_length=128)
    max_capacity: int = Field(gt=0, lt=51)
    lessons: List[LessonData] = []


class UpdateCourseData(BaseModel):
    name_course: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    hours: int = Field(gt=0)
    max_capacity: int = Field(gt=0, lt=51)


class LessonProgress(BaseModel):
    pass