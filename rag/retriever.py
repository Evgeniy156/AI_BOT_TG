"""
Ретривер для поиска релевантных документов
"""
from typing import List, Dict, Any
from rag.vector_store import get_vector_store
from utils.logger import logger


class Retriever:
    """Класс для поиска и формирования контекста из документов"""

    def __init__(self):
        """Инициализация ретривера"""
        self.vector_store = get_vector_store()
        logger.info("Retriever инициализирован")

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Найти релевантные документы по запросу

        Args:
            query: Поисковый запрос
            top_k: Количество результатов

        Returns:
            Список найденных документов с метаданными
        """
        try:
            # Поиск в векторном хранилище
            results = self.vector_store.search(query, n_results=top_k)

            # Форматирование результатов
            documents = []
            if results['documents'] and len(results['documents']) > 0:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else None,
                        'id': results['ids'][0][i] if results['ids'] else None
                    })

            logger.info(f"Найдено {len(documents)} релевантных документов для запроса")
            return documents

        except Exception as e:
            logger.error(f"Ошибка поиска документов: {e}")
            return []

    def format_context(self, documents: List[Dict[str, Any]]) -> str:
        """
        Форматировать найденные документы в контекст для LLM

        Args:
            documents: Список документов

        Returns:
            Отформатированный контекст
        """
        if not documents:
            return "Релевантные документы не найдены."

        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc['metadata'].get('source', 'Unknown')
            content = doc['content']
            context_parts.append(f"[Документ {i} - {source}]\n{content}")

        context = "\n\n".join(context_parts)
        return context

    def retrieve_and_format(self, query: str, top_k: int = 3) -> str:
        """
        Найти и отформатировать контекст одним вызовом

        Args:
            query: Поисковый запрос
            top_k: Количество результатов

        Returns:
            Отформатированный контекст
        """
        documents = self.retrieve(query, top_k=top_k)
        context = self.format_context(documents)
        return context


# Глобальный экземпляр ретривера
_retriever = None


def get_retriever() -> Retriever:
    """Получить глобальный экземпляр ретривера"""
    global _retriever
    if _retriever is None:
        _retriever = Retriever()
    return _retriever
