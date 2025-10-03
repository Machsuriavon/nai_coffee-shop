import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'nairobi-coffee-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///nairobi_coffee.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False