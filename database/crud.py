"""
CRUD операции для работы с базой данных
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker, Session
from database.models import Base, User, SystemRole, Conversation, Message, Document
from bot.config import settings


# Создание синхронного движка для SQLite
engine = create_engine(
    settings.database_url.replace("sqlite://", "sqlite:///"),
    echo=False,
    connect_args={"check_same_thread": False}
)

# Фабрика сессий
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db():
    """Инициализация базы данных"""
    Base.metadata.create_all(bind=engine)

    # Создать дефолтные системные роли
    session = SessionLocal()
    try:
        # Проверить, есть ли роли
        count = session.query(SystemRole).count()
        if count == 0:
            # Создать дефолтные роли
            default_roles = [
                SystemRole(
                    name="assistant",
                    description="Полезный ассистент",
                    prompt_template="Ты полезный ассистент, который помогает пользователям. Отвечай на вопросы четко и по существу."
                ),
                SystemRole(
                    name="expert",
                    description="Эксперт в области",
                    prompt_template="Ты эксперт в данной области. Предоставляй детальные и профессиональные ответы, используя специализированную терминологию."
                ),
                SystemRole(
                    name="teacher",
                    description="Учитель, объясняющий сложные вещи простым языком",
                    prompt_template="Ты учитель, который объясняет сложные концепции простым и понятным языком. Используй примеры и аналогии."
                ),
            ]
            session.add_all(default_roles)
            session.commit()
    finally:
        session.close()


# ========== User CRUD ==========

def get_or_create_user(telegram_id: int, username: str = None, first_name: str = None,
                       last_name: str = None) -> User:
    """Получить или создать пользователя"""
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                is_admin=telegram_id in settings.admin_ids
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        else:
            # Обновить last_active
            user.last_active = datetime.utcnow()
            session.commit()
        return user
    finally:
        session.close()


def update_user_role(telegram_id: int, role_name: str) -> bool:
    """Обновить системную роль пользователя"""
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.current_system_role = role_name
            session.commit()
            return True
        return False
    finally:
        session.close()


def get_user_stats(session: Session) -> dict:
    """Получить статистику пользователей"""
    total_users = session.query(User).count()
    active_today = session.query(User).filter(
        User.last_active >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).count()
    return {
        "total_users": total_users,
        "active_today": active_today
    }


# ========== SystemRole CRUD ==========

def get_system_role(name: str) -> Optional[SystemRole]:
    """Получить системную роль по имени"""
    session = SessionLocal()
    try:
        return session.query(SystemRole).filter(SystemRole.name == name).first()
    finally:
        session.close()


def get_all_system_roles() -> List[SystemRole]:
    """Получить все системные роли"""
    session = SessionLocal()
    try:
        return session.query(SystemRole).all()
    finally:
        session.close()


def create_system_role(name: str, description: str, prompt_template: str,
                       created_by_user_id: int = None) -> SystemRole:
    """Создать новую системную роль"""
    session = SessionLocal()
    try:
        role = SystemRole(
            name=name,
            description=description,
            prompt_template=prompt_template,
            created_by_user_id=created_by_user_id
        )
        session.add(role)
        session.commit()
        session.refresh(role)
        return role
    finally:
        session.close()


# ========== Conversation & Message CRUD ==========

def get_or_create_conversation(telegram_id: int) -> Conversation:
    """Получить или создать активную беседу для пользователя"""
    session = SessionLocal()
    try:
        user = get_or_create_user(telegram_id)

        # Получить последнюю беседу
        conversation = session.query(Conversation).filter(
            Conversation.user_id == user.id
        ).order_by(desc(Conversation.updated_at)).first()

        # Если беседы нет или она старая (>24 часа), создать новую
        if not conversation or (datetime.utcnow() - conversation.updated_at).total_seconds() > 86400:
            conversation = Conversation(user_id=user.id)
            session.add(conversation)
            session.commit()
            session.refresh(conversation)

        return conversation
    finally:
        session.close()


def add_message(conversation_id: int, role: str, content: str, tokens_used: int = None) -> Message:
    """Добавить сообщение в беседу"""
    session = SessionLocal()
    try:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            tokens_used=tokens_used
        )
        session.add(message)

        # Обновить время беседы
        conversation = session.query(Conversation).filter(Conversation.id == conversation_id).first()
        if conversation:
            conversation.updated_at = datetime.utcnow()

        session.commit()
        session.refresh(message)
        return message
    finally:
        session.close()


def get_conversation_history(conversation_id: int, limit: int = 10) -> List[Message]:
    """Получить историю сообщений беседы"""
    session = SessionLocal()
    try:
        messages = session.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(desc(Message.timestamp)).limit(limit).all()
        return list(reversed(messages))
    finally:
        session.close()


def clear_conversation_history(telegram_id: int) -> bool:
    """Очистить историю диалогов пользователя"""
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            # Удалить все беседы пользователя (сообщения удалятся каскадно)
            session.query(Conversation).filter(Conversation.user_id == user.id).delete()
            session.commit()
            return True
        return False
    finally:
        session.close()


# ========== Document CRUD ==========

def add_document(filename: str, file_path: str, file_type: str, file_size: int,
                uploaded_by_telegram_id: int) -> Document:
    """Добавить документ в БД"""
    session = SessionLocal()
    try:
        user = get_or_create_user(uploaded_by_telegram_id)
        document = Document(
            filename=filename,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            uploaded_by_user_id=user.id
        )
        session.add(document)
        session.commit()
        session.refresh(document)
        return document
    finally:
        session.close()


def mark_document_indexed(document_id: int, chunks_count: int):
    """Отметить документ как проиндексированный"""
    session = SessionLocal()
    try:
        document = session.query(Document).filter(Document.id == document_id).first()
        if document:
            document.indexed = True
            document.chunks_count = chunks_count
            session.commit()
    finally:
        session.close()


def get_all_documents() -> List[Document]:
    """Получить все документы"""
    session = SessionLocal()
    try:
        return session.query(Document).order_by(desc(Document.uploaded_at)).all()
    finally:
        session.close()


def get_documents_stats(session: Session) -> dict:
    """Получить статистику по документам"""
    total_docs = session.query(Document).count()
    indexed_docs = session.query(Document).filter(Document.indexed == True).count()
    return {
        "total_documents": total_docs,
        "indexed_documents": indexed_docs
    }
