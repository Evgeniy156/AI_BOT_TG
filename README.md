# Телеграм-бот с базой знаний и RAG

Интеллектуальный телеграм-бот на Python с поддержкой RAG (Retrieval-Augmented Generation), работающий с DeepSeek API и другими бесплатными LLM.

## Возможности

- **RAG-система** - Ответы на основе загруженных документов
- **Векторная база знаний** - ChromaDB для семантического поиска
- **Множество LLM провайдеров** - DeepSeek, Groq, Together AI, OpenRouter
- **Локальные эмбеддинги** - Sentence Transformers (бесплатно)
- **История диалогов** - Контекст сохраняется между сессиями
- **Системные роли** - Ассистент, Учитель, Эксперт
- **Загрузка документов** - TXT, PDF, DOCX, MD
- **Админ-панель** - Статистика и управление базой знаний

## Требования

- Python 3.8+
- Telegram Bot Token (от @BotFather)
- DeepSeek API Key (бесплатный) или другой LLM провайдер

## Установка

### 1. Клонировать репозиторий

```bash
cd AI_BOT_TG
```

### 2. Создать виртуальное окружение

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить конфигурацию

Скопируйте `.env.example` в `.env` и заполните необходимые поля:

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
# Обязательные параметры
TELEGRAM_BOT_TOKEN=your_bot_token_here
DEEPSEEK_API_KEY=your_deepseek_api_key_here
ADMIN_USER_IDS=your_telegram_user_id

# Остальные параметры можно оставить по умолчанию
```

#### Как получить токены:

**Telegram Bot Token:**
1. Найдите @BotFather в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Скопируйте токен

**DeepSeek API Key (бесплатный):**
1. Зарегистрируйтесь на https://platform.deepseek.com/
2. Перейдите в API Keys
3. Создайте новый ключ
4. Скопируйте ключ

**Ваш Telegram User ID:**
1. Напишите боту @userinfobot в Telegram
2. Он вышлет ваш ID

## Запуск

### Базовый запуск

```bash
python bot/main.py
```

### Проверка логов

Логи сохраняются в директории `logs/`:
- `bot.log` - все логи
- `errors.log` - только ошибки

## Использование

### Команды пользователя

- `/start` - Запуск бота
- `/help` - Справка
- `/role` - Сменить системную роль
- `/clear` - Очистить историю диалога

### Команды администратора

- `/admin` - Открыть админ-панель
- Статистика пользователей
- Статистика документов
- Переиндексация базы знаний
- Очистка векторной БД

### Загрузка документов

Просто отправьте боту файл (txt, pdf, docx, md). Бот автоматически:
1. Сохранит файл
2. Разобьет на чанки
3. Создаст эмбеддинги
4. Добавит в векторную БД

После этого можно задавать вопросы по содержимому документа.

## Архитектура

```
AI_BOT_TG/
├── bot/                    # Телеграм-бот
│   ├── config.py          # Конфигурация
│   ├── main.py            # Точка входа
│   ├── handlers/          # Обработчики
│   ├── keyboards/         # Клавиатуры
│   └── middlewares/       # Middleware
├── rag/                   # RAG-система
│   ├── embeddings.py     # Эмбеддинги
│   ├── vector_store.py   # ChromaDB
│   ├── document_loader.py # Загрузка документов
│   └── retriever.py      # Поиск
├── llm/                   # LLM интеграция
│   ├── deepseek.py       # DeepSeek клиент
│   ├── aggregator.py     # Универсальный клиент
│   └── prompts.py        # Шаблоны промптов
├── database/              # База данных
│   ├── models.py         # SQLAlchemy модели
│   └── crud.py           # CRUD операции
├── utils/                 # Утилиты
│   └── logger.py         # Логирование
└── data/                  # Данные
    ├── documents/        # Загруженные файлы
    ├── chroma_db/       # Векторная БД
    └── sqlite.db        # История диалогов
```

## Конфигурация

### Переключение LLM провайдера

В `.env` измените `DEFAULT_LLM_PROVIDER`:

```env
# Варианты: deepseek, groq, together, openrouter
DEFAULT_LLM_PROVIDER=deepseek

# Добавьте соответствующий API ключ
GROQ_API_KEY=your_groq_key_here
```

### Настройка RAG

```env
# Модель эмбеддингов (бесплатная, локальная)
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Размер чанков документов
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Количество релевантных документов в контексте
TOP_K_RESULTS=3
```

### Настройка LLM

```env
# Максимум токенов в ответе
MAX_TOKENS=2000

# Температура генерации (0.0 - 1.0)
TEMPERATURE=0.7
```

## Бесплатные LLM провайдеры

### DeepSeek (Рекомендуется)
- Сайт: https://platform.deepseek.com/
- Модель: deepseek-chat
- Бесплатный tier с хорошими лимитами

### Groq
- Сайт: https://console.groq.com/
- Модели: Llama 3, Mixtral
- Очень быстрые ответы

### Together AI
- Сайт: https://api.together.xyz/
- Множество открытых моделей
- Бесплатные credits при регистрации

### OpenRouter
- Сайт: https://openrouter.ai/
- Доступ к разным моделям через единый API
- Некоторые модели бесплатны

## Решение проблем

### Ошибка: "ModuleNotFoundError"

Убедитесь, что все зависимости установлены:
```bash
pip install -r requirements.txt
```

### Ошибка: "DeepSeek API key не найден"

Проверьте, что в `.env` указан `DEEPSEEK_API_KEY` и файл находится в корне проекта.

### Бот не отвечает на сообщения

1. Проверьте логи в `logs/bot.log`
2. Убедитесь, что TELEGRAM_BOT_TOKEN корректный
3. Проверьте, что бот запущен

### Ошибка при загрузке документов

1. Проверьте формат файла (поддерживаются: txt, pdf, docx, md)
2. Убедитесь, что файл не поврежден
3. Проверьте логи на наличие ошибок обработки

### Медленная работа эмбеддингов

При первом запуске модель sentence-transformers будет загружена (около 90MB). Это происходит один раз.

## Деплой на сервер

### Linux VPS

1. Установите Python 3.8+
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

2. Клонируйте проект и установите зависимости
```bash
cd /opt
git clone <your-repo>
cd AI_BOT_TG
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. Настройте `.env`

4. Создайте systemd service

Создайте файл `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram RAG Bot
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/opt/AI_BOT_TG
Environment="PATH=/opt/AI_BOT_TG/venv/bin"
ExecStart=/opt/AI_BOT_TG/venv/bin/python bot/main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

5. Запустите сервис

```bash
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
```

6. Проверьте статус

```bash
sudo systemctl status telegram-bot
sudo journalctl -u telegram-bot -f
```

## Разработка

### Добавление новой системной роли

Отредактируйте `llm/prompts.py`:

```python
SYSTEM_ROLES = {
    "my_role": {
        "name": "Моя роль",
        "prompt": "Ты ..."
    }
}
```

### Добавление нового LLM провайдера

Отредактируйте `llm/aggregator.py`, добавьте в `_init_client()`:

```python
elif self.provider == "my_provider":
    self.client = OpenAI(
        api_key=settings.my_provider_key,
        base_url="https://api.myprovider.com/v1"
    )
    self.model = "model-name"
```

## Лицензия

MIT License

## Автор

Создано с помощью Claude Sonnet 4.5

## Поддержка

Если возникли вопросы или проблемы, создайте Issue в репозитории.
