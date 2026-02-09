"""
Конфигурация бота из переменных окружения
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    """Настройки приложения"""

    # Telegram
    telegram_bot_token: str = Field(..., env="TELEGRAM_BOT_TOKEN")
    admin_user_ids: str = Field(..., env="ADMIN_USER_IDS")

    # LLM
    deepseek_api_key: str = Field("", env="DEEPSEEK_API_KEY")
    openrouter_api_key: str = Field("", env="OPENROUTER_API_KEY")
    together_api_key: str = Field("", env="TOGETHER_API_KEY")
    groq_api_key: str = Field("", env="GROQ_API_KEY")

    default_llm_provider: str = Field("deepseek", env="DEFAULT_LLM_PROVIDER")
    default_model: str = Field("deepseek-chat", env="DEFAULT_MODEL")
    max_tokens: int = Field(2000, env="MAX_TOKENS")
    temperature: float = Field(0.7, env="TEMPERATURE")

    # RAG
    embedding_model: str = Field("all-MiniLM-L6-v2", env="EMBEDDING_MODEL")
    chunk_size: int = Field(1000, env="CHUNK_SIZE")
    chunk_overlap: int = Field(200, env="CHUNK_OVERLAP")
    top_k_results: int = Field(3, env="TOP_K_RESULTS")

    # Database
    database_url: str = Field("sqlite:///./data/sqlite.db", env="DATABASE_URL")

    # ChromaDB
    chroma_persist_dir: str = Field("./data/chroma_db", env="CHROMA_PERSIST_DIR")
    chroma_collection_name: str = Field("knowledge_base", env="CHROMA_COLLECTION_NAME")

    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def admin_ids(self) -> List[int]:
        """Получить список ID администраторов"""
        return [int(id.strip()) for id in self.admin_user_ids.split(",") if id.strip()]

    def is_admin(self, user_id: int) -> bool:
        """Проверить, является ли пользователь администратором"""
        return user_id in self.admin_ids


# Глобальный экземпляр настроек
settings = Settings()
