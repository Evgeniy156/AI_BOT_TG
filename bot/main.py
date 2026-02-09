"""
Главный файл телеграм-бота
"""
import asyncio
import sys
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from bot.config import settings
from bot.middlewares.auth import AuthMiddleware, AdminOnlyMiddleware
from bot.handlers import user, documents, admin
from database.crud import init_db
from utils.logger import logger, setup_logger


async def main():
    """Запуск бота"""
    # Настройка логирования
    setup_logger(level=settings.log_level)

    logger.info("=" * 50)
    logger.info("Запуск телеграм-бота с базой знаний")
    logger.info("=" * 50)

    # Инициализация базы данных
    logger.info("Инициализация базы данных...")
    try:
        init_db()
        logger.info("[OK] База данных инициализирована")
    except Exception as e:
        logger.error(f"[ERROR] Ошибка инициализации базы данных: {e}")
        sys.exit(1)

    # Инициализация бота
    logger.info("Инициализация бота...")
    try:
        bot = Bot(
            token=settings.telegram_bot_token,
            parse_mode=ParseMode.MARKDOWN
        )
        dp = Dispatcher()
        logger.info("[OK] Бот инициализирован")
    except Exception as e:
        logger.error(f"[ERROR] Ошибка инициализации бота: {e}")
        sys.exit(1)

    # Регистрация middleware
    logger.info("Регистрация middleware...")
    user.router.message.middleware(AuthMiddleware())
    documents.router.message.middleware(AuthMiddleware())
    admin.router.message.middleware(AuthMiddleware())
    admin.router.message.middleware(AdminOnlyMiddleware())

    # Регистрация роутеров
    logger.info("Регистрация обработчиков...")
    dp.include_router(user.router)
    dp.include_router(documents.router)
    dp.include_router(admin.router)

    logger.info("[OK] Обработчики зарегистрированы")

    # Предварительная инициализация компонентов
    logger.info("Инициализация RAG компонентов...")
    try:
        from rag.embeddings import get_embedding_service
        from rag.vector_store import get_vector_store
        from rag.retriever import get_retriever
        from llm.aggregator import get_llm_aggregator

        # Инициализировать эмбеддинги (загрузка модели)
        embedding_service = get_embedding_service()
        logger.info(f"[OK] Эмбеддинги загружены (размерность: {embedding_service.get_embedding_dim()})")

        # Инициализировать векторное хранилище
        vector_store = get_vector_store()
        doc_count = vector_store.get_count()
        logger.info(f"[OK] Векторное хранилище готово (документов: {doc_count})")

        # Инициализировать retriever
        retriever = get_retriever()
        logger.info("[OK] Retriever инициализирован")

        # Инициализировать LLM
        llm = get_llm_aggregator()
        logger.info(f"[OK] LLM провайдер: {llm.provider}")

    except Exception as e:
        logger.error(f"[ERROR] Ошибка инициализации RAG компонентов: {e}")
        logger.warning("Бот запустится, но RAG может работать некорректно")

    # Запуск polling
    logger.info("=" * 50)
    logger.info("[START] Бот запущен и готов к работе!")
    logger.info("=" * 50)

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"[ERROR] Ошибка при работе бота: {e}")
    finally:
        await bot.session.close()
        logger.info("Бот остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Получен сигнал прерывания (Ctrl+C)")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)
