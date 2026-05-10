import json
import uuid
from datetime import datetime

class UUIDGenerator:
    @staticmethod
    def generate():
        return str(uuid.uuid7())

class DetectionResult:
    def __init__(self, object_type: str, conf: float, data: dict = None, timestamp = datetime.now().isoformat()):
        self.id = UUIDGenerator.generate()
        self.timestamp = timestamp
        self.object_type = object_type
        self.conf = round(conf, 4)
        self.data = data or {}

    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "object_type": self.object_type,
            "confidence": self.conf,
            "data": self.data
        }

    def to_json(self):
        return json.dumps(self.to_dict(), ensure_ascii=False)