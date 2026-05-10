from .strategies import TrafficLightStrategy, QRCodeStrategy, DefaultStrategy
from .model import DetectionResult

class DetectionProcessor:
    def __init__(self):
        self.strategies = {
            'traffic_light': TrafficLightStrategy(),
            'qr_code': QRCodeStrategy(),
        }
        self.default_strategy = DefaultStrategy()

    def process_detection(self, class_name, crop_bgr, box, conf, image, mtime) -> DetectionResult:
        strategy = self.strategies.get(class_name, self.default_strategy)
        return strategy.process(crop_bgr, box, conf, image, mtime)