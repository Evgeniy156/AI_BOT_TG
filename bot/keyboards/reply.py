"""
Клавиатуры для бота
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard(is_admin: bool = False) -> ReplyKeyboardMarkup:
    """
    Главная клавиатура

    Args:
        is_admin: Является ли пользователь администратором

    Returns:
        Клавиатура
    """
    buttons = [
        [KeyboardButton(text="❓ Помощь"), KeyboardButton(text="🗑 Очистить историю")],
        [KeyboardButton(text="🎭 Сменить роль"), KeyboardButton(text="📊 Статистика")]
    ]

    if is_admin:
        buttons.append([KeyboardButton(text="⚙️ Админ-панель")])

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        input_field_placeholder="Задайте ваш вопрос..."
    )

    return keyboard


def get_admin_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура админ-панели"""
    buttons = [
        [KeyboardButton(text="👥 Статистика пользователей")],
        [KeyboardButton(text="📚 Статистика документов")],
        [KeyboardButton(text="🔄 Переиндексировать БД")],
        [KeyboardButton(text="🧹 Очистить векторную БД")],
        [KeyboardButton(text="🔙 Назад")]
    ]

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )

    return keyboard


def get_role_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура выбора роли"""
    buttons = [
        [KeyboardButton(text="🤖 Ассистент")],
        [KeyboardButton(text="👨‍🏫 Учитель")],
        [KeyboardButton(text="🎓 Эксперт")],
        [KeyboardButton(text="🔙 Отмена")]
    ]

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    return keyboard
