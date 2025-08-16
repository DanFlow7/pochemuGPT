#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конфигурация приложения
"""

import os

class Config:
    """Класс конфигурации для Telegram бота с ИИ"""
    
    # Настройки Telegram бота
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    
    # Настройки ИИ модели - используем бесплатную русскоязычную модель SberBank AI
    AI_MODEL_NAME = os.getenv('AI_MODEL_NAME', 'sberbank-ai/rugpt3small_based_on_gpt2')  # Бесплатная русская модель
    
    # Альтернативные русскоязычные модели:
    # AI_MODEL_NAME = 'ai-forever/rugpt3medium_based_on_gpt2'  # Средняя русская модель
    # AI_MODEL_NAME = 'cointegrated/rut5-base-multitask'       # T5 для русского языка
    # AI_MODEL_NAME = 'microsoft/DialoGPT-medium'              # Английская (но работает с русским)
    
    # Настройки генерации текста
    MAX_RESPONSE_LENGTH = int(os.getenv('MAX_RESPONSE_LENGTH', '150'))  # Максимальная длина ответа в токенах
    MAX_MESSAGE_LENGTH = int(os.getenv('MAX_MESSAGE_LENGTH', '2000'))   # Максимальная длина сообщения в символах
    
    # Настройки контекста
    MAX_CONTEXT_MESSAGES = int(os.getenv('MAX_CONTEXT_MESSAGES', '5'))  # Количество сообщений в контексте
    
    # Настройки keep-alive сервера
    KEEP_ALIVE_PORT = int(os.getenv('KEEP_ALIVE_PORT', '5000'))
    
    # Настройки автоперезагрузки
    RESTART_INTERVAL_MINUTES = int(os.getenv('RESTART_INTERVAL_MINUTES', '1199'))  # 19:59
    
    # Настройки логирования
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    HIDE_MESSAGE_LOGS = os.getenv('HIDE_MESSAGE_LOGS', 'true').lower() == 'true'
    
    # Настройки модели
    MODEL_TEMPERATURE = float(os.getenv('MODEL_TEMPERATURE', '0.8'))
    MODEL_TOP_P = float(os.getenv('MODEL_TOP_P', '0.9'))
    MODEL_REPETITION_PENALTY = float(os.getenv('MODEL_REPETITION_PENALTY', '1.1'))
    
    @classmethod
    def validate_config(cls):
        """Проверяет корректность конфигурации"""
        errors = []
        
        if not cls.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN не установлен")
        
        if cls.MAX_RESPONSE_LENGTH <= 0:
            errors.append("MAX_RESPONSE_LENGTH должен быть больше 0")
            
        if cls.MAX_MESSAGE_LENGTH <= 0:
            errors.append("MAX_MESSAGE_LENGTH должен быть больше 0")
            
        if cls.RESTART_INTERVAL_MINUTES <= 0:
            errors.append("RESTART_INTERVAL_MINUTES должен быть больше 0")
        
        if errors:
            raise ValueError(f"Ошибки конфигурации: {'; '.join(errors)}")
        
        return True
    
    @classmethod
    def print_config(cls):
        """Выводит текущую конфигурацию (без секретных данных)"""
        print("📋 Текущая конфигурация:")
        print(f"   🤖 Модель ИИ: {cls.AI_MODEL_NAME}")
        print(f"   📝 Макс. длина ответа: {cls.MAX_RESPONSE_LENGTH} токенов")
        print(f"   💬 Макс. длина сообщения: {cls.MAX_MESSAGE_LENGTH} символов")
        print(f"   🔄 Перезагрузка через: {cls.RESTART_INTERVAL_MINUTES} минут")
        print(f"   🌐 Keep-alive порт: {cls.KEEP_ALIVE_PORT}")
        print(f"   📊 Уровень логов: {cls.LOG_LEVEL}")
        print(f"   🔒 Скрытие логов сообщений: {cls.HIDE_MESSAGE_LOGS}")
