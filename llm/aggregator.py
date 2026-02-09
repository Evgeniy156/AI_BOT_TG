"""
Универсальный агрегатор для разных LLM провайдеров
"""
from typing import List, Dict, Optional
from openai import OpenAI
from bot.config import settings
from llm.deepseek import DeepSeekClient
from utils.logger import logger


class LLMAggregator:
    """Универсальный клиент для работы с разными LLM провайдерами"""

    def __init__(self, provider: str = None):
        """
        Инициализация агрегатора

        Args:
            provider: Название провайдера (deepseek, groq, together, openrouter)
        """
        self.provider = provider or settings.default_llm_provider
        self.client = None

        self._init_client()

    def _init_client(self):
        """Инициализировать клиент для выбранного провайдера"""
        try:
            if self.provider == "deepseek":
                if not settings.deepseek_api_key:
                    raise ValueError("DEEPSEEK_API_KEY не установлен")
                self.client = DeepSeekClient()
                logger.info("Инициализирован DeepSeek провайдер")

            elif self.provider == "groq":
                if not settings.groq_api_key:
                    raise ValueError("GROQ_API_KEY не установлен")
                self.client = OpenAI(
                    api_key=settings.groq_api_key,
                    base_url="https://api.groq.com/openai/v1"
                )
                self.model = "mixtral-8x7b-32768"
                logger.info("Инициализирован Groq провайдер")

            elif self.provider == "together":
                if not settings.together_api_key:
                    raise ValueError("TOGETHER_API_KEY не установлен")
                self.client = OpenAI(
                    api_key=settings.together_api_key,
                    base_url="https://api.together.xyz/v1"
                )
                self.model = "mistralai/Mixtral-8x7B-Instruct-v0.1"
                logger.info("Инициализирован Together AI провайдер")

            elif self.provider == "openrouter":
                if not settings.openrouter_api_key:
                    raise ValueError("OPENROUTER_API_KEY не установлен")
                self.client = OpenAI(
                    api_key=settings.openrouter_api_key,
                    base_url="https://openrouter.ai/api/v1"
                )
                self.model = "mistralai/mistral-7b-instruct"
                logger.info("Инициализирован OpenRouter провайдер")

            else:
                raise ValueError(f"Неизвестный провайдер: {self.provider}")

        except Exception as e:
            logger.error(f"Ошибка инициализации провайдера {self.provider}: {e}")
            # Fallback на DeepSeek
            if self.provider != "deepseek" and settings.deepseek_api_key:
                logger.info("Переключение на DeepSeek как fallback")
                self.provider = "deepseek"
                self.client = DeepSeekClient()
            else:
                raise

    def generate(self, messages: List[Dict[str, str]], max_tokens: int = None,
                temperature: float = None) -> Dict[str, any]:
        """
        Генерация ответа через выбранного провайдера

        Args:
            messages: Список сообщений
            max_tokens: Максимальное количество токенов
            temperature: Температура генерации

        Returns:
            Словарь с ответом и метаданными
        """
        try:
            max_tokens = max_tokens or settings.max_tokens
            temperature = temperature or settings.temperature

            # Для DeepSeek используем его метод
            if self.provider == "deepseek":
                return self.client.generate(messages, max_tokens, temperature)

            # Для остальных используем стандартный OpenAI интерфейс
            logger.info(f"Отправка запроса в {self.provider}")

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
                    "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                    "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                    "total_tokens": response.usage.total_tokens if response.usage else 0
                },
                "finish_reason": response.choices[0].finish_reason
            }

            logger.info(f"Ответ получен от {self.provider}")
            return result

        except Exception as e:
            logger.error(f"Ошибка генерации через {self.provider}: {e}")

            # Попытка fallback на другой провайдер
            if self.provider != "deepseek" and settings.deepseek_api_key:
                logger.warning(f"Попытка fallback на DeepSeek")
                try:
                    fallback_client = DeepSeekClient()
                    return fallback_client.generate(messages, max_tokens, temperature)
                except Exception as fallback_error:
                    logger.error(f"Fallback также не удался: {fallback_error}")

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
            Словарь с ответом
        """
        return self.generate(messages, max_tokens, temperature)


# Глобальный экземпляр агрегатора
_llm_aggregator = None


def get_llm_aggregator() -> LLMAggregator:
    """Получить глобальный экземпляр LLM агрегатора"""
    global _llm_aggregator
    if _llm_aggregator is None:
        _llm_aggregator = LLMAggregator()
    return _llm_aggregator
