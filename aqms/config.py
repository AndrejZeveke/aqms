import os

API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
LAT = 55.7558
LON = 37.6173
POLLUTANT = "pm2_5"
PAST_DAYS = 1
EMA_ALPHA = 0.3
BUFFER_CAPACITY = 200

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "aqms.sqlite")
KEY_FILE = os.path.join(BASE_DIR, "fernet.key")
SIGNAL_PNG = os.path.join(BASE_DIR, "signal.png")
RESTORED_PNG = os.path.join(BASE_DIR, "signal_restored.png")