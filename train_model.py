from ultralytics import YOLO

model = YOLO('yolo11n.pt')

model.train(
    data='./dataset/data.yaml',
    epochs=100,
    imgsz=320,
    batch=8,
    name='traffic_light_custom',
    device='cpu',
    workers=2
)