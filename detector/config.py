import os

# Model settings
MODEL_PATH = os.getenv('MODEL_PATH', './resources/best.pt')
IMAGE_SIZE = int(os.getenv('IMAGE_SIZE', '320'))
CONFIDENCE = float(os.getenv('CONFIDENCE', '0.95'))
MIN_CROP_SIZE = int(os.getenv('MIN_CROP_SIZE', '10'))

# HSV settings
COLOR_THRESHOLD = float(os.getenv('COLOR_THRESHOLD', '0.005'))
MIN_SATURATION = int(os.getenv('MIN_SATURATION', '5'))

# Kafka settings
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9094')
KAFKA_TOPIC = os.getenv('KAFKA_TOPIC', 'camera_events_test')
KAFKA_CLIENT_ID = os.getenv('KAFKA_CLIENT_ID', 'detector-service')

# Watch directory
WATCH_DIR = os.getenv('WATCH_DIR', '/home/steppp1518/Projects/7_sem/camera_captures')

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
WINDOW_MS = 0.2         # 100 мс — брать только свежие файлы
CLEANUP_AGE = 0.3        # 200 мс — удалять всё старше
POLL_INTERVAL = 0.01     # 10 мс — высокая частота опроса
CLEANUP_INTERVAL = 0.1   # 100 мс — как часто уборщик проверяет
PROCESSING_NAME = ".processing_image"
EXTENSION_MAP = {'.jpg': '.jpg', '.jpeg': '.jpg', '.png': '.png', '.bmp': '.bmp', '.tiff': '.tiff'}