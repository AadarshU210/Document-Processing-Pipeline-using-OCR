from sqlmodel import SQLModel
from db.session import engine
from models import models

def init_db():
    SQLModel.metadata.create_all(bind=engine)