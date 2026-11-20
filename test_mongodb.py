import pymongo

uri="mongodb+srv://manasdeepkaur29_db_user:manasgul@cluster0.2xjrjwd.mongodb.net/"

client = pymongo.MongoClient(uri)

try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")
except Exception as e:
    print("Connection failed:", e)