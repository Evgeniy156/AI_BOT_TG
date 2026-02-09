"""
Обработчики для загрузки документов
"""
import os
from pathlib import Path
from aiogram import Router, F
from aiogram.types import Message
import aiofiles

from database import crud
from rag.document_loader import get_document_loader
from rag.vector_store import get_vector_store
from utils.logger import logger

router = Router()

# Поддерживаемые типы файлов
SUPPORTED_TYPES = ['.txt', '.pdf', '.docx', '.doc', '.md']


@router.message(F.document)
async def handle_document(message: Message):
    """Обработка загруженных документов"""
    document = message.document
    file_name = document.file_name
    file_ext = Path(file_name).suffix.lower()

    # Проверка типа файла
    if file_ext not in SUPPORTED_TYPES:
        await message.answer(
            f"❌ Неподдерживаемый тип файла.\n\n"
            f"Поддерживаемые форматы: {', '.join(SUPPORTED_TYPES)}"
        )
        return

    await message.answer("📥 Загружаю документ...")

    try:
        # Скачать файл
        file = await message.bot.get_file(document.file_id)
        file_path = Path(f"data/documents/{file_name}")

        # Создать директорию если не существует
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Скачать файл
        await message.bot.download_file(file.file_path, file_path)

        logger.info(f"Файл {file_name} загружен от пользователя {message.from_user.id}")

        # Сохранить в БД
        db_document = crud.add_document(
            filename=file_name,
            file_path=str(file_path),
            file_type=file_ext,
            file_size=document.file_size,
            uploaded_by_telegram_id=message.from_user.id
        )

        await message.answer("⚙️ Обрабатываю документ и создаю индексы...")

        # Обработать документ
        document_loader = get_document_loader()
        chunks, metadatas = document_loader.process_document(str(file_path), source_name=file_name)

        # Добавить в векторное хранилище
        vector_store = get_vector_store()
        vector_store.add_documents(chunks, metadatas)

        # Отметить как проиндексированный
        crud.mark_document_indexed(db_document.id, len(chunks))

        logger.info(f"Документ {file_name} успешно проиндексирован ({len(chunks)} чанков)")

        await message.answer(
            f"✅ Документ **{file_name}** успешно загружен и проиндексирован!\n\n"
            f"Создано чанков: {len(chunks)}\n"
            f"Теперь вы можете задавать вопросы по содержимому этого документа."
        )

    except Exception as e:
        logger.error(f"Ошибка обработки документа {file_name}: {e}")
        await message.answer(
            f"❌ Произошла ошибка при обработке документа:\n{str(e)}\n\n"
            f"Попробуйте загрузить файл позже."
        )
