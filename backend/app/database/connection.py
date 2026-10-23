import os

from pymongo import MongoClient
from dotenv import load_dotenv


load_dotenv()


MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME", "karatgraph")


if not MONGODB_URL:
    raise ValueError("MONGODB_URL is not configured")


client = MongoClient(MONGODB_URL)

database = client[DATABASE_NAME]