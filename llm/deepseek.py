"""
Клиент для DeepSeek API
"""
from typing import List, Dict, Optional
from openai import OpenAI
from bot.config import settings
from utils.logger import logger


class DeepSeekClient:
    """Клиент для работы с DeepSeek API"""

    def __init__(self, api_key: str = None, model: str = None):
        """
        Инициализация клиента

        Args:
            api_key: API ключ DeepSeek
            model: Название модели
        """
        self.api_key = api_key or settings.deepseek_api_key
        self.model = model or "deepseek-chat"

        if not self.api_key:
            raise ValueError("DeepSeek API key не найден. Установите DEEPSEEK_API_KEY в .env")

        # Инициализация клиента через OpenAI SDK (DeepSeek совместим)
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.deepseek.com"
        )

        logger.info(f"DeepSeek клиент инициализирован (модель: {self.model})")

    def generate(self, messages: List[Dict[str, str]], max_tokens: int = None,
                temperature: float = None) -> Dict[str, any]:
        """
        Генерация ответа

        Args:
            messages: Список сообщений для модели
            max_tokens: Максимальное количество токенов
            temperature: Температура генерации

        Returns:
            Словарь с ответом и метаданными
        """
        try:
            max_tokens = max_tokens or settings.max_tokens
            temperature = temperature or settings.temperature

            logger.info(f"Отправка запроса в DeepSeek (модель: {self.model})")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )

            result = {
                "content": response.choices[0].message.content,
                "model": response.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                "finish_reason": response.choices[0].finish_reason
            }

            logger.info(f"Ответ получен. Токены: {result['usage']['total_tokens']}")
            return result

        except Exception as e:
            logger.error(f"Ошибка генерации ответа DeepSeek: {e}")
            raise

    async def generate_async(self, messages: List[Dict[str, str]], max_tokens: int = None,
                           temperature: float = None) -> Dict[str, any]:
        """
        Асинхронная генерация ответа

        Args:
            messages: Список сообщений
            max_tokens: Максимальное количество токенов
            temperature: Температура генерации

        Returns:
            Словарь с ответом и метаданными
        """
        # Для простоты используем синхронную версию
        # В production можно использовать httpx для async запросов
        return self.generate(messages, max_tokens, temperature)


# Глобальный экземпляр клиента
_deepseek_client = None


def get_deepseek_client() -> DeepSeekClient:
    """Получить глобальный экземпляр DeepSeek клиента"""
    global _deepseek_client
    if _deepseek_client is None:
        _deepseek_client = DeepSeekClient()
    return _deepseek_client
