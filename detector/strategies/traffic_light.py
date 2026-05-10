import cv2
import numpy as np
from .base import DetectionStrategy
from ..model import DetectionResult, TrafficLightColor
import datetime

class TrafficLightStrategy(DetectionStrategy):
    def process(self, crop_bgr, box, conf, image, mtime) -> DetectionResult:
        color = self._get_color(crop_bgr)
        x1, y1, x2, y2 = box

        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(image, color.get_name(), (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        iso_time = datetime.datetime.fromtimestamp(mtime).isoformat()

        return DetectionResult(
            object_type="traffic_light",
            conf=conf,
            data={"color": color.get_name()},
            timestamp=iso_time
        )

    def _get_color(self, crop_bgr):
        hsv = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2HSV)
        min_sat = 5

        red_mask = cv2.inRange(hsv, np.array([0, min_sat, 40]), np.array([20, 255, 255])) | \
                   cv2.inRange(hsv, np.array([155, min_sat, 40]), np.array([180, 255, 255]))
        yellow_mask = cv2.inRange(hsv, np.array([20, min_sat, 40]), np.array([40, 255, 255]))
        green_mask = cv2.inRange(hsv, np.array([40, min_sat, 40]), np.array([90, 255, 255]))

        counts = {
            'red': cv2.countNonZero(red_mask),
            'yellow': cv2.countNonZero(yellow_mask),
            'green': cv2.countNonZero(green_mask)
        }
        cols = {
            'red': TrafficLightColor.RED,
            'yellow': TrafficLightColor.YELLOW,
            'green': TrafficLightColor.GREEN
        }
        max_color = max(counts, key=counts.get)
        total = crop_bgr.shape[0] * crop_bgr.shape[1]

        if counts[max_color] < total * 0.005:
            return TrafficLightColor.OFF

        return cols.get(max_color, TrafficLightColor.OFF)