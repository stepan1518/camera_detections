import cv2
import time
import signal
import sys
import subprocess
from pathlib import Path
from ultralytics import YOLO
from detector.config import (
    MODEL_PATH, IMAGE_SIZE, CONFIDENCE, MIN_CROP_SIZE,
    KAFKA_BOOTSTRAP_SERVERS, KAFKA_CLIENT_ID, KAFKA_TOPIC, WATCH_DIR,
    CLEANUP_AGE, CLEANUP_INTERVAL, WINDOW_MS, IMAGE_EXTENSIONS, POLL_INTERVAL, PROCESSING_NAME, EXTENSION_MAP
)
from detector.processor import DetectionProcessor
from detector.messaging import KafkaProducerService

running = False
cleanup_proc = None


def signal_handler(sig, frame):
    global running
    print("\n🛑 Завершаем работу...")
    running = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def main():
    global running, cleanup_proc

    model = YOLO(MODEL_PATH)
    kafka = KafkaProducerService(KAFKA_BOOTSTRAP_SERVERS, KAFKA_CLIENT_ID)
    processor = DetectionProcessor()
    watch_dir = Path(WATCH_DIR)

    if not watch_dir.exists():
        print(f"❌ Директория {watch_dir} не существует")
        sys.exit(1)

    # Уборщик: НЕ трогает .processing_image*
    cleanup_code = """
import time
from pathlib import Path
watch = Path('%s')
cleanup_age = %f
cleanup_interval = %f
while True:
    now = time.time()
    try:
        for f in watch.iterdir():
            if not f.name.startswith('.processing'):
                if f.is_file() and f.stat().st_mtime < now - cleanup_age:
                    try:
                        f.unlink()
                    except:
                        pass
    except:
        pass
    time.sleep(cleanup_interval)
""" % (str(watch_dir), CLEANUP_AGE, CLEANUP_INTERVAL)

    cleanup_proc = subprocess.Popen(
        [sys.executable, '-c', cleanup_code],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    # Чистим старые processing файлы при старте
    for f in watch_dir.glob(f"{PROCESSING_NAME}*"):
        try:
            f.unlink()
        except:
            pass

    print(f"🔍 Мониторим директорию: {watch_dir}")
    print(f"⚡ Окно свежести: {WINDOW_MS * 1000:.0f} мс, очистка старше {CLEANUP_AGE * 1000:.0f} мс")

    running = True
    while running:
        now = time.time()
        for f in watch_dir.iterdir():
            if not f.is_file() or f.suffix.lower() not in IMAGE_EXTENSIONS:
                continue

            # Пропускаем скрытые файлы
            if f.name.startswith('.'):
                continue

            try:
                mtime = f.stat().st_mtime
                size = f.stat().st_size
            except FileNotFoundError:
                continue

            # Файл старый или пустой — пропускаем
            if now - mtime > WINDOW_MS or size == 0:
                continue

            # Переименовываем в фиксированное имя
            ext = EXTENSION_MAP.get(f.suffix.lower(), f.suffix)
            processing_path = watch_dir / f"{PROCESSING_NAME}{ext}"

            # Удаляем старый processing если есть
            if processing_path.exists():
                try:
                    processing_path.unlink()
                except:
                    pass

            try:
                f.rename(processing_path)
            except (FileNotFoundError, PermissionError):
                continue

            # Проверяем, что файл не пустой после переименования
            try:
                if processing_path.stat().st_size == 0:
                    processing_path.unlink()
                    continue
            except FileNotFoundError:
                continue

            try:
                results = model.predict(
                    str(processing_path), imgsz=IMAGE_SIZE, conf=CONFIDENCE, verbose=False
                )
            except Exception as e:
                print(f"   ❌ Ошибка предсказания: {e}")
                try:
                    processing_path.unlink()
                except:
                    pass
                continue

            r = results[0]
            boxes = r.boxes

            if boxes is not None and len(boxes) > 0:
                img = cv2.imread(str(processing_path))
                if img is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                        conf = box.conf[0].item()
                        cls_id = int(box.cls[0].item())
                        class_name = model.names[cls_id]

                        crop = img[y1:y2, x1:x2]
                        if crop.shape[0] < MIN_CROP_SIZE or crop.shape[1] < MIN_CROP_SIZE:
                            continue

                        result = processor.process_detection(
                            class_name, crop, (x1, y1, x2, y2), conf, img, mtime
                        )
                        kafka.send(KAFKA_TOPIC, result)

            # Удаляем processing файл
            try:
                processing_path.unlink()
            except FileNotFoundError:
                pass

        time.sleep(POLL_INTERVAL)

    # Чистое завершение
    print("[Kafka] Буфер продюсера очищен.")
    kafka.flush()

    # Подчищаем processing файл
    for f in watch_dir.glob(f"{PROCESSING_NAME}*"):
        try:
            f.unlink()
        except:
            pass

    if cleanup_proc:
        cleanup_proc.terminate()
        try:
            cleanup_proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            cleanup_proc.kill()

    print("👋 Работа завершена")


if __name__ == "__main__":
    main()