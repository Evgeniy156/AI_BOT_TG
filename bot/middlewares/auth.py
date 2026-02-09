"""
Middleware для проверки прав доступа
"""
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message
from bot.config import settings
from utils.logger import logger


class AuthMiddleware(BaseMiddleware):
    """Middleware для логирования и проверки пользователей"""

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        """
        Обработка сообщения

        Args:
            handler: Следующий обработчик
            event: Сообщение
            data: Дополнительные данные

        Returns:
            Результат обработки
        """
        user = event.from_user

        # Логирование
        logger.info(
            f"Сообщение от пользователя: {user.id} (@{user.username}) - "
            f"'{event.text[:50] if event.text else 'media'}'"
        )

        # Проверка, является ли пользователь админом
        is_admin = settings.is_admin(user.id)
        data["is_admin"] = is_admin

        # Продолжить обработку
        return await handler(event, data)


class AdminOnlyMiddleware(BaseMiddleware):
    """Middleware для ограничения доступа только админам"""

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        """Проверить, является ли пользователь администратором"""
        user_id = event.from_user.id

        if not settings.is_admin(user_id):
            logger.warning(f"Пользователь {user_id} попытался использовать админ-команду")
            await event.answer("⛔️ У вас нет прав для выполнения этой команды.")
            return

        return await handler(event, data)
