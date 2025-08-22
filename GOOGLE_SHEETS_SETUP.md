# Настройка Google Sheets API для TelegramHusband

## Шаг 1: Создание проекта в Google Cloud Console

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект или выберите существующий
3. Включите Google Sheets API:
   - Перейдите в "APIs & Services" > "Library"
   - Найдите "Google Sheets API" и включите его

## Шаг 2: Создание Service Account

1. В Google Cloud Console перейдите в "APIs & Services" > "Credentials"
2. Нажмите "Create Credentials" > "Service Account"
3. Заполните форму:
   - Name: `telegram-husband-bot`
   - Description: `Service account for Telegram Husband bot`
4. Нажмите "Create and Continue"
5. Пропустите шаги с ролями (нажмите "Done")

## Шаг 3: Создание ключа

1. В списке Service Accounts найдите созданный аккаунт
2. Нажмите на email аккаунта
3. Перейдите на вкладку "Keys"
4. Нажмите "Add Key" > "Create new key"
5. Выберите "JSON" формат
6. Скачайте файл и переименуйте его в `credentials.json`
7. Поместите файл в корневую папку проекта

## Шаг 4: Настройка доступа к Google Sheets

1. Откройте вашу Google таблицу: https://docs.google.com/spreadsheets/d/1r0T8ACW2U1eRR4O2iNq7XXGDOS-6pnPgIrp6Ol-J7yc/edit?usp=sharing
2. Нажмите "Share" (в правом верхнем углу)
3. Добавьте email вашего Service Account (находится в файле credentials.json в поле "client_email")
4. Дайте права "Editor"

## Шаг 5: Структура таблицы

Убедитесь, что в вашей таблице есть лист с названием "MESSAGES" и в колонке A находятся сообщения:

```
A
---
Что на ужин?
Купила хлеб?
Забрать молоко по пути?
...
```

## Шаг 6: Переменные окружения

Добавьте в файл `.env`:

```env
GOOGLE_CREDENTIALS_FILE=credentials.json
```

## Команды бота

- `/refresh` - обновить сообщения из Google Sheets
- `/sendnow` - отправить случайное сообщение сейчас
- `/status` - показать статус подписки
- `/time HH:MM` - изменить время отправки
- `/stop` - остановить подписку
- `/start` - начать подписку

## Безопасность

⚠️ **ВАЖНО**: Никогда не коммитьте файл `credentials.json` в Git!
Добавьте его в `.gitignore`:

```
credentials.json
```

## Устранение неполадок

1. **Ошибка "File not found"**: Проверьте, что файл `credentials.json` находится в корневой папке проекта
2. **Ошибка "Permission denied"**: Убедитесь, что Service Account имеет доступ к таблице
3. **Ошибка "Sheet not found"**: Проверьте, что лист называется именно "MESSAGES"
4. **Пустые сообщения**: Проверьте, что в колонке A есть данные
