from pymongo import MongoClient
from config import MONGODB_URI

client = MongoClient(MONGODB_URI)
db = client["netravisiondb"]

# collections
analyses_collection = db["analyses"]

def init_db():
    # Index on analysis_id for fast O(log N) lookups
    analyses_collection.create_index("analysis_id", unique=True)