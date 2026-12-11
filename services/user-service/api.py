from fastapi import FastAPI, Depends, Header, HTTPException
from db.Database import Database
from .app.service import EnrollmentService
from .container import build_enrollment_service 

app = FastAPI()
db = Database()