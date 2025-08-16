#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Обертка для автоматического перезапуска бота при сбоях
"""

import os
import sys
import time
import subprocess
import logging
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - WRAPPER - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_bot():
    """Запуск основного приложения с автоперезапуском"""
    restart_count = 0
    max_restarts = 1000  # Максимум перезапусков
    
    while restart_count < max_restarts:
        try:
            logger.info(f"🚀 Запуск бота (попытка #{restart_count + 1})")
            logger.info(f"⏰ Время: {datetime.now()}")
            
            # Запускаем основное приложение
            result = subprocess.run([sys.executable, "main.py"], 
                                  capture_output=False, 
                                  text=True)
            
            # Если процесс завершился
            if result.returncode == 0:
                logger.info("✅ Приложение завершилось корректно")
                break
            else:
                logger.warning(f"⚠️ Приложение завершилось с кодом {result.returncode}")
                
        except Exception as e:
            logger.error(f"❌ Ошибка при запуске: {e}")
        
        restart_count += 1
        
        # Пауза перед перезапуском
        wait_time = min(30, 5 + restart_count * 2)  # От 7 до 30 секунд
        logger.info(f"🔄 Перезапуск через {wait_time} секунд...")
        time.sleep(wait_time)
    
    if restart_count >= max_restarts:
        logger.error("🛑 Достигнуто максимальное количество перезапусков")

if __name__ == "__main__":
    logger.info("🎬 Запуск системы автоперезапуска")
    run_bot()