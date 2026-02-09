"""
Обработчики пользовательских команд и сообщений
"""
from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import crud
from rag.retriever import get_retriever
from llm.aggregator import get_llm_aggregator
from llm.prompts import format_rag_prompt, SYSTEM_ROLES
from bot.keyboards.reply import get_main_keyboard, get_role_keyboard
from utils.logger import logger

router = Router()


class UserStates(StatesGroup):
    """Состояния пользователя"""
    choosing_role = State()


@router.message(CommandStart())
async def cmd_start(message: Message, is_admin: bool = False):
    """Обработчик команды /start"""
    user = message.from_user

    # Регистрация пользователя
    db_user = crud.get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )

    logger.info(f"Пользователь {user.id} запустил бота")

    welcome_text = f"""
👋 Привет, {user.first_name}!

Я интеллектуальный бот с базой знаний, работающий на основе RAG (Retrieval-Augmented Generation).

🤖 **Мои возможности:**
• Отвечаю на вопросы на основе загруженных документов
• Поддерживаю историю диалога
• Могу менять стиль общения (роли)
• Принимаю документы для пополнения базы знаний

📝 **Как использовать:**
1. Отправьте мне ваш вопрос текстовым сообщением
2. Загрузите документы (txt, pdf, docx, md) для пополнения базы
3. Используйте кнопки меню для дополнительных функций

Текущая роль: **{SYSTEM_ROLES.get(db_user.current_system_role, SYSTEM_ROLES['assistant'])['name']}**

❓ Задайте ваш вопрос или отправьте команду /help для справки.
"""

    await message.answer(welcome_text, reply_markup=get_main_keyboard(is_admin))


@router.message(Command("help"))
@router.message(F.text == "❓ Помощь")
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = """
📖 **Справка по командам:**

**Основные команды:**
/start - Запуск бота и регистрация
/help - Эта справка
/role - Сменить системную роль
/clear - Очистить историю диалога

**Работа с базой знаний:**
• Просто отправьте вопрос текстовым сообщением
• Загрузите документ для добавления в базу знаний
• Поддерживаемые форматы: txt, pdf, docx, md

**Кнопки меню:**
❓ Помощь - Показать эту справку
🗑 Очистить историю - Удалить историю диалогов
🎭 Сменить роль - Выбрать стиль общения
📊 Статистика - Ваша статистика использования

**Системные роли:**
🤖 Ассистент - Универсальный помощник
👨‍🏫 Учитель - Объясняет простым языком
🎓 Эксперт - Детальные профессиональные ответы
"""

    await message.answer(help_text)


@router.message(Command("role"))
@router.message(F.text == "🎭 Сменить роль")
async def cmd_role(message: Message, state: FSMContext):
    """Обработчик смены роли"""
    await state.set_state(UserStates.choosing_role)
    await message.answer(
        "Выберите роль для общения:",
        reply_markup=get_role_keyboard()
    )


@router.message(UserStates.choosing_role, F.text.in_(["🤖 Ассистент", "👨‍🏫 Учитель", "🎓 Эксперт"]))
async def process_role_choice(message: Message, state: FSMContext, is_admin: bool = False):
    """Обработка выбора роли"""
    role_mapping = {
        "🤖 Ассистент": "assistant",
        "👨‍🏫 Учитель": "teacher",
        "🎓 Эксперт": "expert"
    }

    role = role_mapping.get(message.text)
    if role:
        crud.update_user_role(message.from_user.id, role)
        role_name = SYSTEM_ROLES[role]["name"]
        await message.answer(
            f"✅ Роль изменена на: **{role_name}**",
            reply_markup=get_main_keyboard(is_admin)
        )
    await state.clear()


@router.message(UserStates.choosing_role, F.text == "🔙 Отмена")
async def cancel_role_choice(message: Message, state: FSMContext, is_admin: bool = False):
    """Отмена выбора роли"""
    await state.clear()
    await message.answer("Отменено", reply_markup=get_main_keyboard(is_admin))


@router.message(Command("clear"))
@router.message(F.text == "🗑 Очистить историю")
async def cmd_clear_history(message: Message):
    """Очистка истории диалога"""
    success = crud.clear_conversation_history(message.from_user.id)
    if success:
        await message.answer("✅ История диалога очищена")
    else:
        await message.answer("❌ Ошибка при очистке истории")


@router.message(F.text == "📊 Статистика")
async def cmd_stats(message: Message):
    """Статистика пользователя"""
    user = crud.get_or_create_user(message.from_user.id)
    conversation = crud.get_or_create_conversation(message.from_user.id)
    messages = crud.get_conversation_history(conversation.id, limit=100)

    total_messages = len([m for m in messages if m.role == "user"])
    total_tokens = sum([m.tokens_used or 0 for m in messages])

    stats_text = f"""
📊 **Ваша статистика:**

Регистрация: {user.created_at.strftime("%d.%m.%Y")}
Последняя активность: {user.last_active.strftime("%d.%m.%Y %H:%M")}
Текущая роль: **{SYSTEM_ROLES.get(user.current_system_role, SYSTEM_ROLES['assistant'])['name']}**

Сообщений отправлено: {total_messages}
Токенов использовано: {total_tokens}
"""

    await message.answer(stats_text)


@router.message(F.text)
async def handle_text_message(message: Message):
    """Обработка текстовых сообщений с RAG"""
    user = crud.get_or_create_user(message.from_user.id)
    conversation = crud.get_or_create_conversation(message.from_user.id)

    # Сохранить сообщение пользователя
    crud.add_message(conversation.id, "user", message.text)

    # Отправить "печатает..."
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        # Получить ретривер и найти релевантные документы
        retriever = get_retriever()
        context = retriever.retrieve_and_format(message.text, top_k=3)

        # Получить историю
        history_messages = crud.get_conversation_history(conversation.id, limit=10)
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in history_messages[:-1]  # Исключить последнее сообщение
        ]

        # Сформировать промпт
        messages = format_rag_prompt(
            question=message.text,
            context=context,
            history=history[-6:] if len(history) > 6 else history,  # Последние 3 пары
            system_role=user.current_system_role
        )

        # Получить ответ от LLM
        llm = get_llm_aggregator()
        response = await llm.generate_async(messages)

        answer = response["content"]
        tokens_used = response["usage"]["total_tokens"]

        # Сохранить ответ
        crud.add_message(conversation.id, "assistant", answer, tokens_used)

        # Отправить ответ
        await message.answer(answer)

        logger.info(f"Ответ отправлен пользователю {message.from_user.id}. Токены: {tokens_used}")

    except Exception as e:
        logger.error(f"Ошибка обработки сообщения: {e}")
        await message.answer(
            "❌ Произошла ошибка при обработке вашего запроса. Попробуйте позже."
        )
