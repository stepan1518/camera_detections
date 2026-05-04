import json
from ..model import DetectionResult

def save_results_to_json(results: list[DetectionResult], filepath="detections.json"):
    data = [r.to_dict() for r in results]
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"💾 Результаты сохранены в {filepath}")