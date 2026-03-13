import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    WECHAT_APP_ID = os.getenv("WECHAT_APP_ID")
    WECHAT_APP_SECRET = os.getenv("WECHAT_APP_SECRET")
    WECHAT_PROXY = os.getenv("WECHAT_PROXY")
    
    NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "glm-4-7-flash")
    FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "minimax-m2-1-250106")
    
    BING_API_KEY = os.getenv("BING_API_KEY")
    UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY")
    
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    CHART_DIR = os.path.join(DATA_DIR, "charts")
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    IMAGE_DIR = os.path.join(DATA_DIR, "images")
    
    MIN_WORD_COUNT = int(os.getenv("MIN_WORD_COUNT", "800"))
    MAX_WORD_COUNT = int(os.getenv("MAX_WORD_COUNT", "5000"))
    MAX_REVISION_ATTEMPTS = int(os.getenv("MAX_REVISION_ATTEMPTS", "2"))
    
    for dir_path in [DATA_DIR, CHART_DIR, LOG_DIR, IMAGE_DIR]:
        os.makedirs(dir_path, exist_ok=True)

settings = Settings()
