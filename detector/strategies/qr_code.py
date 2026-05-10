import cv2
from .base import DetectionStrategy
from ..model import DetectionResult

class QRCodeStrategy(DetectionStrategy):
    def process(self, crop_bgr, box, conf, image, mtime) -> DetectionResult:
        x1, y1, x2, y2 = box

        qr_detector = cv2.QRCodeDetector()
        data, _, _ = qr_detector.detectAndDecode(crop_bgr)

        cv2.rectangle(image, (x1, y1), (x2, y2), (255, 0, 0), 3)
        label = f"QR: {data[:15]}..." if data and len(data) > 15 else f"QR: {data}"
        cv2.putText(image, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        return DetectionResult(
            object_type="qr_code",
            conf=conf,
            data={
                "content": data if data else None,
                "decoded": bool(data)
            }
        )