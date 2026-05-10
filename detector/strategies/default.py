import cv2
from .base import DetectionStrategy
from ..model import DetectionResult

class DefaultStrategy(DetectionStrategy):
    def process(self, crop_bgr, box, conf, image, mtime) -> DetectionResult:
        x1, y1, x2, y2 = box
        cv2.rectangle(image, (x1, y1), (x2, y2), (128, 128, 128), 2)
        return DetectionResult(object_type="unknown", conf=conf)