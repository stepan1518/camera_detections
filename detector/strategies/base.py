from abc import ABC, abstractmethod
from ..model import DetectionResult

class DetectionStrategy(ABC):
    @abstractmethod
    def process(self, crop_bgr, box, conf, image, mtime) -> DetectionResult:
        pass