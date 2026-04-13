import os

class Config:
    SECRET_KEY = "secret-key"

    SQLALCHEMY_DATABASE_URI = "postgresql://postgres:123456@localhost:5432/week5db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False