"""
Вспомогательные функции
"""
from datetime import datetime
from typing import Optional


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """
    Форматировать timestamp для отображения

    Args:
        dt: Datetime объект (если None - текущее время)

    Returns:
        Отформатированная строка
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%d.%m.%Y %H:%M:%S")


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Обрезать текст до указанной длины

    Args:
        text: Исходный текст
        max_length: Максимальная длина
        suffix: Суффикс для обрезанного текста

    Returns:
        Обрезанный текст
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_file_size(size_bytes: int) -> str:
    """
    Форматировать размер файла для отображения

    Args:
        size_bytes: Размер в байтах

    Returns:
        Отформатированная строка (например, "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def escape_markdown(text: str) -> str:
    """
    Экранировать специальные символы Markdown

    Args:
        text: Исходный текст

    Returns:
        Экранированный текст
    """
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in special_chars:
        text = text.replace(char, f'\\{char}')
    return text
