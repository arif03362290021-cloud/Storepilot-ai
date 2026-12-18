from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "StorePilot AI"
    database_url: str = "sqlite:///./storepilot.db"
    ai_provider: str = "groq"
    ai_model: str = "llama-3.3-70b-versatile"
    groq_api_key: str = ""
    openrouter_api_key: str = ""
    gemini_api_key: str = ""
    frontend_origin: str = "http://localhost:5173"
    jwt_secret: str = ""
    access_token_minutes: int = 60 * 24 * 7
    cookie_secure: bool = False
    cookie_samesite: str = "lax"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
