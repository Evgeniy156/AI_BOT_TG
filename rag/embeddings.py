"""
Генерация эмбеддингов с помощью sentence-transformers
"""
from typing import List, Union
from sentence_transformers import SentenceTransformer
from bot.config import settings
from utils.logger import logger


class EmbeddingService:
    """Сервис для генерации эмбеддингов"""

    def __init__(self, model_name: str = None):
        """
        Инициализация модели эмбеддингов

        Args:
            model_name: Название модели (по умолчанию из настроек)
        """
        self.model_name = model_name or settings.embedding_model
        logger.info(f"Загрузка модели эмбеддингов: {self.model_name}")

        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Модель {self.model_name} успешно загружена")
        except Exception as e:
            logger.error(f"Ошибка загрузки модели эмбеддингов: {e}")
            raise

    def embed_text(self, text: str) -> List[float]:
        """
        Создать эмбеддинг для одного текста

        Args:
            text: Текст для эмбеддинга

        Returns:
            Вектор эмбеддинга
        """
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Ошибка создания эмбеддинга: {e}")
            raise

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Создать эмбеддинги для нескольких текстов

        Args:
            texts: Список текстов

        Returns:
            Список векторов эмбеддингов
        """
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
            return [emb.tolist() for emb in embeddings]
        except Exception as e:
            logger.error(f"Ошибка создания batch эмбеддингов: {e}")
            raise

    def get_embedding_dim(self) -> int:
        """Получить размерность эмбеддингов"""
        return self.model.get_sentence_embedding_dimension()


# Глобальный экземпляр сервиса эмбеддингов
_embedding_service = None


def get_embedding_service() -> EmbeddingService:
    """Получить глобальный экземпляр сервиса эмбеддингов"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
