import os

class Config:
    GRID_URL = os.getenv("GRID_URL", "http://localhost:4444")
    BROWSER = os.getenv("BROWSER", "chrome")
    IMPLICIT_WAIT = int(os.getenv("IMPLICIT_WAIT", "10"))
    EXPLICIT_WAIT = int(os.getenv("EXPLICIT_WAIT", "30"))
    BASE_URL = os.getenv("BASE_URL", "https://the-internet.herokuapp.com")
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"

    WINDOW_WIDTH = int(os.getenv("WINDOW_WIDTH", "1920"))
    WINDOW_HEIGHT = int(os.getenv("WINDOW_HEIGHT", "1080"))
    VALID_USERNAME = os.getenv("VALID_USERNAME", "tomsmith")
    VALID_PASSWORD = os.getenv("VALID_PASSWORD", "SuperSecretPassword!")
    PARALLEL_WORKERS = os.getenv("PARALLEL_WORKERS", "auto")

    @classmethod
    def get_grid_url(cls) -> str:
        return cls.GRID_URL

    @classmethod
    def get_base_url(cls) -> str:
        return cls.BASE_URL

    @classmethod
    def print_config(cls):
        print("=" * 50)
        print("Current Configuration:")
        print(f"  GRID_URL:         {cls.GRID_URL}")
        print(f"  BROWSER:          {cls.BROWSER}")
        print(f"  HEADLESS:         {cls.HEADLESS}")
        print(f"  BASE_URL:         {cls.BASE_URL}")
        print("=" * 50)
