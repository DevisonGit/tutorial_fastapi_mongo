from pymongo import AsyncMongoClient

from app.core.settings import Settings


def connect_to_mongo():
    client = AsyncMongoClient(Settings().MONGODB_URL)
    return client


def get_collection():
    client = connect_to_mongo()
    db = client.get_database('college')
    return db.get_collection('students')
