import json, os

base = "/home/steppp1518/Projects/7_sem/Traffic Light-Folder- camera_captures.coco"

for split in ["train", "valid", "test"]:
    json_path = os.path.join(base, split, "_annotations.coco.json")
    with open(json_path) as f:
        data = json.load(f)

    images = {img["id"]: img["file_name"] for img in data["images"]}

    for ann in data["annotations"]:
        img_id = ann["image_id"]
        fname = images[img_id].replace(".png", ".txt")
        x, y, w, h = map(float, ann["bbox"])
        img_w, img_h = 512.0, 512.0

        cx = (x + w / 2) / img_w
        cy = (y + h / 2) / img_h
        nw = w / img_w
        nh = h / img_h

        with open(os.path.join(base, split, "labels", fname), "a") as f:
            f.write(f"0 {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}\n")

print("✅ Готово!")