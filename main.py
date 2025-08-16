#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Главный файл приложения - запускает Telegram бота с ИИ
"""

import os
import sys
import threading
import time
import schedule
import logging
from datetime import datetime
from dotenv import load_dotenv
from bot import TelegramBot
from keep_alive import keep_alive

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Загружаем переменные окружения
load_dotenv()

def restart_program():
    """Функция для перезапуска программы"""
    logger.info("🔄 Автоматическая перезагрузка через 1199 минут...")
    logger.info(f"⏰ Время перезапуска: {datetime.now()}")
    time.sleep(2)
    os.execv(sys.executable, ['python'] + sys.argv)

def setup_auto_restart():
    """Настройка автоматической перезагрузки"""
    # Перезагрузка каждые 600 минут (10 часов) для более частых перезапусков
    schedule.every(600).minutes.do(restart_program)
    
    def run_scheduler():
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Проверяем каждую минуту
            except Exception as e:
                logger.error(f"Ошибка в планировщике: {e}")
                time.sleep(60)
    
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    logger.info("⏰ Автоматическая перезагрузка настроена на 600 минут (10 часов)")

def main():
    """Основная функция"""
    logger.info("🤖 Запуск Telegram бота с ИИ...")
    logger.info(f"⏰ Время запуска: {datetime.now()}")
    
    # Проверяем наличие токена
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        logger.error("❌ Ошибка: TELEGRAM_BOT_TOKEN не найден в переменных окружения!")
        logger.error("📝 Создайте .env файл с токеном бота или установите переменную окружения")
        return
    
    try:
        # Запускаем keep-alive сервер
        logger.info("🌐 Запуск keep-alive сервера...")
        keep_alive()
        
        # Настраиваем автоматическую перезагрузку
        setup_auto_restart()
        
        # Создаем и запускаем бота
        bot = TelegramBot(bot_token)
        logger.info("✅ Бот успешно запущен!")
        logger.info("📱 Готов к обработке сообщений...")
        
        # Запускаем бота
        bot.run()
        
    except KeyboardInterrupt:
        logger.info("\n👋 Получен сигнал остановки. Завершение работы...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        logger.error("🔄 Завершение для перезапуска внешней системой...")
        # Не перезапускаем здесь - пусть это сделает run.py
        sys.exit(1)

if __name__ == "__main__":
    main()
