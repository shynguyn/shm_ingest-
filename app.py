from flask import Flask, request, jsonify
from pymongo import MongoClient
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME   = os.getenv("DB_NAME", "shm")
COLL_NAME = os.getenv("COLL_NAME", "adxl")

client = MongoClient(MONGO_URI)  # pool kết nối dùng chung
db = client[DB_NAME]
coll = db[COLL_NAME]

app = Flask(__name__)

@app.route("/health", methods=["GET"])
def health():
    print(f"[HEALTH] from {request.remote_addr}")
    return jsonify({"status": "ok", "time": datetime.now(timezone.utc).isoformat()})
# nhan dl 
@app.route("/ingest_echo", methods=["POST"])
def ingest_echo():
    # Trả lời ngay để test đường mạng/Firewall từ ESP32 tới Flask
    data = request.get_json(silent=True) or {}
    print(f"[ECHO]  from {request.remote_addr}: {data}")
    return jsonify({"ok": True, "echo": data}), 200
#ghi dl vao mongo
@app.route("/ingest", methods=["POST"])
def ingest():
    try:
        data = request.get_json(force=True, silent=False)
        print(f"[INGEST] from {request.remote_addr}: {data}")

        # validate tối thiểu
        for k in ("gx", "gy", "gz"):
            if k not in data:
                return jsonify({"ok": False, "error": f"Missing field: {k}"}), 400

        data.setdefault("device_id", "node-01")
        data["ts"] = datetime.now(timezone.utc)

        res = coll.insert_one(data) #//
        return jsonify({"ok": True, "inserted_id": str(res.inserted_id)}), 201
    except Exception as e:
        print("[ERROR]", e)
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    # nhớ đang lắng 0.0.0.0:5000 (OK)
    app.run(host="0.0.0.0", port=5000, debug=True)
