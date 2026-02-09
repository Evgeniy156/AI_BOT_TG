"""
Загрузка и обработка документов разных форматов
"""
import os
from typing import List, Dict, Any, Tuple
from pathlib import Path
from datetime import datetime

# Document loaders
import PyPDF2
from docx import Document as DocxDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter

from bot.config import settings
from utils.logger import logger


class DocumentLoader:
    """Класс для загрузки и обработки документов"""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        Инициализация загрузчика документов

        Args:
            chunk_size: Размер чанка
            chunk_overlap: Размер перекрытия между чанками
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

        # Инициализация сплиттера
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

        logger.info(f"DocumentLoader инициализирован (chunk_size={self.chunk_size}, overlap={self.chunk_overlap})")

    def load_txt(self, file_path: str) -> str:
        """
        Загрузить текстовый файл

        Args:
            file_path: Путь к файлу

        Returns:
            Содержимое файла
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            logger.info(f"Загружен TXT файл: {file_path}")
            return content
        except UnicodeDecodeError:
            # Попытка с другой кодировкой
            with open(file_path, 'r', encoding='cp1251') as f:
                content = f.read()
            logger.info(f"Загружен TXT файл (cp1251): {file_path}")
            return content

    def load_pdf(self, file_path: str) -> str:
        """
        Загрузить PDF файл

        Args:
            file_path: Путь к файлу

        Returns:
            Извлеченный текст
        """
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"

            logger.info(f"Загружен PDF файл ({len(pdf_reader.pages)} страниц): {file_path}")
            return text
        except Exception as e:
            logger.error(f"Ошибка загрузки PDF: {e}")
            raise

    def load_docx(self, file_path: str) -> str:
        """
        Загрузить DOCX файл

        Args:
            file_path: Путь к файлу

        Returns:
            Извлеченный текст
        """
        try:
            doc = DocxDocument(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            logger.info(f"Загружен DOCX файл ({len(doc.paragraphs)} параграфов): {file_path}")
            return text
        except Exception as e:
            logger.error(f"Ошибка загрузки DOCX: {e}")
            raise

    def load_md(self, file_path: str) -> str:
        """
        Загрузить Markdown файл

        Args:
            file_path: Путь к файлу

        Returns:
            Содержимое файла
        """
        return self.load_txt(file_path)

    def load_document(self, file_path: str) -> str:
        """
        Автоматически определить тип и загрузить документ

        Args:
            file_path: Путь к файлу

        Returns:
            Содержимое документа
        """
        file_ext = Path(file_path).suffix.lower()

        if file_ext == '.txt':
            return self.load_txt(file_path)
        elif file_ext == '.pdf':
            return self.load_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self.load_docx(file_path)
        elif file_ext == '.md':
            return self.load_md(file_path)
        else:
            raise ValueError(f"Неподдерживаемый формат файла: {file_ext}")

    def split_text(self, text: str) -> List[str]:
        """
        Разделить текст на чанки

        Args:
            text: Исходный текст

        Returns:
            Список чанков
        """
        chunks = self.text_splitter.split_text(text)
        logger.info(f"Текст разделен на {len(chunks)} чанков")
        return chunks

    def process_document(self, file_path: str, source_name: str = None) -> Tuple[List[str], List[Dict[str, Any]]]:
        """
        Обработать документ: загрузить и разделить на чанки с метаданными

        Args:
            file_path: Путь к файлу
            source_name: Имя источника (по умолчанию - имя файла)

        Returns:
            Кортеж (список чанков, список метаданных)
        """
        # Загрузить документ
        text = self.load_document(file_path)

        # Разделить на чанки
        chunks = self.split_text(text)

        # Создать метаданные
        source = source_name or Path(file_path).name
        metadatas = [
            {
                "source": source,
                "chunk_id": i,
                "total_chunks": len(chunks),
                "timestamp": datetime.now().isoformat(),
                "file_path": file_path
            }
            for i in range(len(chunks))
        ]

        logger.info(f"Документ '{source}' обработан: {len(chunks)} чанков")
        return chunks, metadatas

    def process_directory(self, dir_path: str) -> Tuple[List[str], List[Dict[str, Any]]]:
        """
        Обработать все документы в директории

        Args:
            dir_path: Путь к директории

        Returns:
            Кортеж (список всех чанков, список всех метаданных)
        """
        all_chunks = []
        all_metadatas = []

        supported_extensions = ['.txt', '.pdf', '.docx', '.doc', '.md']

        for file_path in Path(dir_path).rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                try:
                    chunks, metadatas = self.process_document(str(file_path))
                    all_chunks.extend(chunks)
                    all_metadatas.extend(metadatas)
                except Exception as e:
                    logger.error(f"Ошибка обработки файла {file_path}: {e}")

        logger.info(f"Обработано файлов из директории '{dir_path}': {len(all_chunks)} чанков")
        return all_chunks, all_metadatas


# Глобальный экземпляр загрузчика
_document_loader = None


def get_document_loader() -> DocumentLoader:
    """Получить глобальный экземпляр загрузчика документов"""
    global _document_loader
    if _document_loader is None:
        _document_loader = DocumentLoader()
    return _document_loader
