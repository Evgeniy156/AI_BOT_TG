"""
Системные роли и шаблоны промптов
"""
from typing import List, Dict

# Системные роли по умолчанию
SYSTEM_ROLES = {
    "assistant": {
        "name": "Ассистент",
        "prompt": "Ты полезный ассистент, который помогает пользователям. Отвечай на вопросы четко, по существу и на русском языке."
    },
    "expert": {
        "name": "Эксперт",
        "prompt": "Ты эксперт в данной области. Предоставляй детальные и профессиональные ответы, используя специализированную терминологию. Отвечай на русском языке."
    },
    "teacher": {
        "name": "Учитель",
        "prompt": "Ты учитель, который объясняет сложные концепции простым и понятным языком. Используй примеры и аналогии. Отвечай на русском языке."
    },
}


# Шаблон промпта для RAG
RAG_PROMPT_TEMPLATE = """На основе предоставленного контекста ответь на вопрос пользователя.

Контекст из базы знаний:
{context}

Вопрос: {question}

Инструкции:
1. Используй только информацию из предоставленного контекста
2. Если в контексте нет информации для ответа, честно скажи об этом
3. Отвечай четко и по существу на русском языке
4. Если возможно, ссылайся на конкретные документы из контекста
"""


# Шаблон промпта с историей диалога
RAG_WITH_HISTORY_TEMPLATE = """На основе предоставленного контекста и истории диалога ответь на вопрос пользователя.

Контекст из базы знаний:
{context}

История диалога:
{history}

Вопрос: {question}

Инструкции:
1. Учитывай историю предыдущего общения
2. Используй информацию из контекста для ответа
3. Если в контексте нет нужной информации, скажи об этом
4. Отвечай на русском языке четко и по существу
"""


def format_rag_prompt(question: str, context: str, history: List[Dict[str, str]] = None,
                      system_role: str = "assistant") -> List[Dict[str, str]]:
    """
    Форматировать промпт для RAG системы

    Args:
        question: Вопрос пользователя
        context: Контекст из базы знаний
        history: История диалога
        system_role: Название системной роли

    Returns:
        Список сообщений для LLM
    """
    # Получить системную роль
    role_prompt = SYSTEM_ROLES.get(system_role, SYSTEM_ROLES["assistant"])["prompt"]

    messages = [
        {"role": "system", "content": role_prompt}
    ]

    # Добавить историю если есть
    if history and len(history) > 0:
        history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])
        user_prompt = RAG_WITH_HISTORY_TEMPLATE.format(
            context=context,
            history=history_text,
            question=question
        )
    else:
        user_prompt = RAG_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

    messages.append({"role": "user", "content": user_prompt})

    return messages


def format_simple_prompt(question: str, system_role: str = "assistant") -> List[Dict[str, str]]:
    """
    Форматировать простой промпт без RAG

    Args:
        question: Вопрос пользователя
        system_role: Название системной роли

    Returns:
        Список сообщений для LLM
    """
    role_prompt = SYSTEM_ROLES.get(system_role, SYSTEM_ROLES["assistant"])["prompt"]

    messages = [
        {"role": "system", "content": role_prompt},
        {"role": "user", "content": question}
    ]

    return messages
