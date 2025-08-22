#!/usr/bin/env python3
"""
Тестовый скрипт для проверки подключения к Google Sheets
"""

import os
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Конфигурация
GOOGLE_SHEETS_URL = "https://docs.google.com/spreadsheets/d/1r0T8ACW2U1eRR4O2iNq7XXGDOS-6pnPgIrp6Ol-J7yc/edit?usp=sharing"
SHEET_NAME = "MESSAGES"
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

def test_google_sheets_connection():
    """
    Тестирует подключение к Google Sheets
    """
    print("🔍 Тестирование подключения к Google Sheets...")
    
    # Проверяем наличие файла с учетными данными
    if not os.path.exists(GOOGLE_CREDENTIALS_FILE):
        print(f"❌ Файл {GOOGLE_CREDENTIALS_FILE} не найден!")
        print("📝 Создайте файл credentials.json согласно инструкции в GOOGLE_SHEETS_SETUP.md")
        return False
    
    try:
        # Настройка аутентификации
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_FILE, scopes=scope)
        gc = gspread.authorize(credentials)
        
        print("✅ Аутентификация прошла успешно")
        
        # Открываем таблицу по URL
        spreadsheet = gc.open_by_url(GOOGLE_SHEETS_URL)
        print("✅ Таблица открыта успешно")
        
        # Получаем лист MESSAGES
        worksheet = spreadsheet.worksheet(SHEET_NAME)
        print(f"✅ Лист '{SHEET_NAME}' найден")
        
        # Получаем все значения из колонки A
        all_values = worksheet.col_values(1)
        
        # Фильтруем пустые строки и заголовки
        messages = [msg.strip() for msg in all_values if msg.strip() and msg.strip() != "MESSAGES"]
        
        if messages:
            print(f"✅ Получено {len(messages)} сообщений:")
            for i, msg in enumerate(messages[:5], 1):  # Показываем первые 5
                print(f"   {i}. {msg}")
            if len(messages) > 5:
                print(f"   ... и еще {len(messages) - 5} сообщений")
            return True
        else:
            print("❌ Не найдено сообщений в колонке A")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

if __name__ == "__main__":
    success = test_google_sheets_connection()
    if success:
        print("\n🎉 Тест прошел успешно! Бот готов к работе.")
    else:
        print("\n💡 Проверьте настройки согласно инструкции в GOOGLE_SHEETS_SETUP.md")
