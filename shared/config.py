from starlette.config import Config

config = Config(".env")

PROJECT_NAME = "FastAPI_base_project"
DESCRIPTION = "FastAPI backend base project"
DEBUG: bool = False
TIMEZONE: str = "America/Caracas"

VERSION = "1.0.0"
API_PREFIX = "/api/v1"

DATABASE_URL = config("DATABASE_URL", cast=str)
SCHEMA_NAME = config("SCHEMA_NAME", cast=str)
TEST_DATABASE_URL = config("TEST_DATABASE_URL", cast=str)

ALLOWED_ORIGINS: list[str] = ["*"]
ALLOWED_METHODS: list[str] = ["*"]
ALLOWED_HEADERS: list[str] = ["*"]
