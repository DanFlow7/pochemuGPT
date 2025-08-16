#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Keep-alive сервер для мониторинга работы бота
"""

import threading
from flask import Flask, jsonify
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/ping')
def ping():
    """Endpoint для мониторинга состояния бота"""
    return jsonify({
        'status': 'alive',
        'message': 'Telegram bot is running',
        'service': 'telegram-ai-bot'
    }), 200

@app.route('/health')
def health():
    """Расширенный endpoint для проверки здоровья"""
    return jsonify({
        'status': 'healthy',
        'uptime': 'running',
        'timestamp': datetime.now().isoformat(),
        'components': {
            'telegram_bot': 'active',
            'ai_model': 'loaded',
            'keep_alive': 'running'
        }
    }), 200

@app.route('/')
def root():
    """Корневой endpoint"""
    return jsonify({
        'service': 'Telegram AI Bot',
        'version': '1.0.0',
        'description': 'Бесплатный Telegram бот с ИИ на русском языке',
        'endpoints': {
            '/ping': 'Простая проверка статуса',
            '/health': 'Детальная проверка здоровья',
            '/': 'Информация о сервисе'
        }
    }), 200

def keep_alive():
    """Запускает keep-alive сервер в отдельном потоке"""
    def run():
        # Отключаем логи Flask для чистоты вывода
        import logging
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.ERROR)
        
        # Запускаем сервер на порту 5000
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,
            use_reloader=False
        )
    
    # Запускаем сервер в отдельном потоке
    server_thread = threading.Thread(target=run, daemon=True)
    server_thread.start()
    
    print("🌐 Keep-alive сервер запущен на http://0.0.0.0:5000")
    print("📡 Доступные endpoints:")
    print("   • GET /ping - проверка статуса")
    print("   • GET /health - детальная проверка")
    print("   • GET / - информация о сервисе")

if __name__ == "__main__":
    keep_alive()
    
    # Держим основной поток активным для тестирования
    try:
        import time
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\nОстановка keep-alive сервера...")
