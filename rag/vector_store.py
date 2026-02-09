"""
Векторное хранилище на базе ChromaDB
"""
from typing import List, Dict, Any, Optional
import chromadb
from datetime import datetime

from bot.config import settings
from rag.embeddings import get_embedding_service
from utils.logger import logger


class VectorStore:
    """Класс для работы с векторным хранилищем ChromaDB"""

    def __init__(self):
        """Инициализация ChromaDB"""
        logger.info(f"Инициализация ChromaDB в {settings.chroma_persist_dir}")

        try:
            # Создать клиент ChromaDB с персистентностью (новый API)
            self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

            # Получить или создать коллекцию
            self.collection = self.client.get_or_create_collection(
                name=settings.chroma_collection_name,
                metadata={"description": "Knowledge base documents"}
            )

            # Инициализировать сервис эмбеддингов
            self.embedding_service = get_embedding_service()

            logger.info(f"ChromaDB успешно инициализирована. Коллекция: {settings.chroma_collection_name}")
            logger.info(f"Количество документов в коллекции: {self.collection.count()}")

        except Exception as e:
            logger.error(f"Ошибка инициализации ChromaDB: {e}")
            raise

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]] = None,
                     ids: List[str] = None) -> int:
        """
        Добавить документы в векторное хранилище

        Args:
            texts: Список текстов (чанков)
            metadatas: Метаданные для каждого чанка
            ids: ID для каждого чанка (если None, генерируются автоматически)

        Returns:
            Количество добавленных документов
        """
        try:
            if not texts:
                logger.warning("Попытка добавить пустой список документов")
                return 0

            # Генерация ID если не предоставлены
            if ids is None:
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                ids = [f"doc_{timestamp}_{i}" for i in range(len(texts))]

            # Генерация эмбеддингов
            logger.info(f"Генерация эмбеддингов для {len(texts)} документов...")
            embeddings = self.embedding_service.embed_batch(texts)

            # Добавление в коллекцию
            self.collection.add(
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas or [{} for _ in texts],
                ids=ids
            )

            logger.info(f"Успешно добавлено {len(texts)} документов")
            return len(texts)

        except Exception as e:
            logger.error(f"Ошибка добавления документов: {e}")
            raise

    def search(self, query: str, n_results: int = None) -> Dict[str, Any]:
        """
        Поиск релевантных документов

        Args:
            query: Поисковый запрос
            n_results: Количество результатов (по умолчанию из настроек)

        Returns:
            Результаты поиска с документами, метаданными и расстояниями
        """
        try:
            if n_results is None:
                n_results = settings.top_k_results

            # Генерация эмбеддинга для запроса
            query_embedding = self.embedding_service.embed_text(query)

            # Поиск
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )

            logger.info(f"Найдено {len(results['documents'][0]) if results['documents'] else 0} релевантных документов")
            return results

        except Exception as e:
            logger.error(f"Ошибка поиска: {e}")
            raise

    def get_all_documents(self) -> Dict[str, Any]:
        """Получить все документы из коллекции"""
        try:
            results = self.collection.get()
            return results
        except Exception as e:
            logger.error(f"Ошибка получения документов: {e}")
            raise

    def delete_by_ids(self, ids: List[str]):
        """
        Удалить документы по ID

        Args:
            ids: Список ID документов для удаления
        """
        try:
            self.collection.delete(ids=ids)
            logger.info(f"Удалено {len(ids)} документов")
        except Exception as e:
            logger.error(f"Ошибка удаления документов: {e}")
            raise

    def delete_by_metadata(self, metadata_filter: Dict[str, Any]):
        """
        Удалить документы по метаданным

        Args:
            metadata_filter: Фильтр по метаданным
        """
        try:
            self.collection.delete(where=metadata_filter)
            logger.info(f"Документы с фильтром {metadata_filter} удалены")
        except Exception as e:
            logger.error(f"Ошибка удаления по метаданным: {e}")
            raise

    def clear_collection(self):
        """Очистить всю коллекцию"""
        try:
            # Удалить коллекцию и создать заново
            self.client.delete_collection(name=settings.chroma_collection_name)
            self.collection = self.client.create_collection(
                name=settings.chroma_collection_name,
                metadata={"description": "Knowledge base documents"}
            )
            logger.info("Коллекция успешно очищена")
        except Exception as e:
            logger.error(f"Ошибка очистки коллекции: {e}")
            raise

    def get_count(self) -> int:
        """Получить количество документов в коллекции"""
        return self.collection.count()


# Глобальный экземпляр векторного хранилища
_vector_store = None


def get_vector_store() -> VectorStore:
    """Получить глобальный экземпляр векторного хранилища"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
