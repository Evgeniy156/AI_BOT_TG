"""
Обработчики админ-команд
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from database import crud
from database.crud import SessionLocal
from rag.vector_store import get_vector_store
from rag.document_loader import get_document_loader
from bot.keyboards.reply import get_admin_keyboard, get_main_keyboard
from utils.logger import logger

router = Router()


@router.message(Command("admin"))
@router.message(F.text == "⚙️ Админ-панель")
async def cmd_admin(message: Message):
    """Открыть админ-панель"""
    await message.answer(
        "🔧 **Админ-панель**\n\n"
        "Выберите действие:",
        reply_markup=get_admin_keyboard()
    )


@router.message(F.text == "👥 Статистика пользователей")
async def admin_user_stats(message: Message):
    """Статистика пользователей"""
    session = SessionLocal()
    try:
        stats = crud.get_user_stats(session)

        stats_text = f"""
📊 **Статистика пользователей:**

Всего пользователей: {stats['total_users']}
Активных сегодня: {stats['active_today']}
"""

        await message.answer(stats_text)
    finally:
        session.close()


@router.message(F.text == "📚 Статистика документов")
async def admin_doc_stats(message: Message):
    """Статистика документов"""
    session = SessionLocal()
    try:
        stats = crud.get_documents_stats(session)
        vector_store = get_vector_store()
        vector_count = vector_store.get_count()

        stats_text = f"""
📚 **Статистика документов:**

Всего документов: {stats['total_documents']}
Проиндексировано: {stats['indexed_documents']}
Чанков в векторной БД: {vector_count}
"""

        await message.answer(stats_text)
    finally:
        session.close()


@router.message(F.text == "🔄 Переиндексировать БД")
async def admin_reindex(message: Message):
    """Переиндексация всех документов"""
    await message.answer("⚙️ Начинаю переиндексацию всех документов...")

    try:
        # Получить все документы
        documents = crud.get_all_documents()

        if not documents:
            await message.answer("❌ Нет документов для индексации")
            return

        # Очистить векторную БД
        vector_store = get_vector_store()
        vector_store.clear_collection()

        # Обработать каждый документ
        document_loader = get_document_loader()
        total_chunks = 0

        for doc in documents:
            try:
                chunks, metadatas = document_loader.process_document(
                    doc.file_path,
                    source_name=doc.filename
                )
                vector_store.add_documents(chunks, metadatas)
                crud.mark_document_indexed(doc.id, len(chunks))
                total_chunks += len(chunks)

                logger.info(f"Переиндексирован документ: {doc.filename}")

            except Exception as e:
                logger.error(f"Ошибка переиндексации {doc.filename}: {e}")

        await message.answer(
            f"✅ Переиндексация завершена!\n\n"
            f"Документов: {len(documents)}\n"
            f"Чанков создано: {total_chunks}"
        )

    except Exception as e:
        logger.error(f"Ошибка переиндексации: {e}")
        await message.answer(f"❌ Ошибка переиндексации: {str(e)}")


@router.message(F.text == "🧹 Очистить векторную БД")
async def admin_clear_vector_db(message: Message):
    """Очистка векторной БД"""
    try:
        vector_store = get_vector_store()
        vector_store.clear_collection()

        await message.answer("✅ Векторная БД успешно очищена")
        logger.info(f"Векторная БД очищена администратором {message.from_user.id}")

    except Exception as e:
        logger.error(f"Ошибка очистки векторной БД: {e}")
        await message.answer(f"❌ Ошибка: {str(e)}")


@router.message(F.text == "🔙 Назад")
async def admin_back(message: Message, is_admin: bool = True):
    """Вернуться в главное меню"""
    await message.answer(
        "Главное меню:",
        reply_markup=get_main_keyboard(is_admin)
    )
