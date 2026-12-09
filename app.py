import os
from flask import Flask, jsonify
from pymongo import MongoClient, ReturnDocument

app = Flask(__name__)

# Read MongoDB connection details from environment variables
mongo_uri = os.getenv("MONGO_URI", "mongodb://mongo-service:27017/")
client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)
db = client["visitor_db"]
counters = db["counters"]

@app.route("/")
def home():
    # Atomically increment the shared visitor counter in MongoDB
    doc = counters.find_one_and_update(
        {"_id": "page_hits"},
        {"$inc": {"count": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER
    )
    greeting = os.getenv("APP_GREETING", "Hello from Kubernetes + MongoDB!")
    return jsonify({
        "message": greeting,
        "total_persistent_visits": doc["count"],
        "served_by_pod": os.getenv("HOSTNAME", "unknown")
    })

@app.route("/health")
def health():
    try:
        # Verify MongoDB connection is alive
        client.admin.command("ping")
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
