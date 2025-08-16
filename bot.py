#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram бот с интеграцией ИИ для общения на русском языке
"""

import logging
import asyncio
from telegram import Update
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    filters, 
    ContextTypes
)
from telegram.constants import ChatAction
from ai_model import AIModel
from config import Config

# Настройка логирования (скрываем детали сообщений)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - Bot Activity',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self, token):
        self.token = token
        self.ai_model = AIModel()
        self.config = Config()
        
        # Инициализация приложения
        self.application = Application.builder().token(token).build()
        
        # Регистрация обработчиков
        self.setup_handlers()
        
        print("🧠 ИИ модель готова к инициализации...")
        # Модель будет инициализирована при первом запросе

    def setup_handlers(self):
        """Настройка обработчиков команд и сообщений"""
        
        # Команды
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        
        # Обработка всех текстовых сообщений
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        welcome_text = (
            "👋 Привет! Я ИИ-бот для общения на русском языке.\n\n"
            "🤖 Я могу:\n"
            "• Отвечать на ваши вопросы\n"
            "• Поддерживать диалог\n"
            "• Работать в групповых чатах\n\n"
            "💬 Просто напишите мне сообщение, и я отвечу!\n"
            "📝 Используйте /help для получения дополнительной информации."
        )
        await update.message.reply_text(welcome_text)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /help"""
        help_text = (
            "🆘 Помощь по использованию бота:\n\n"
            "🔹 Личные сообщения: просто напишите мне\n"
            "🔹 Групповые чаты: упомяните меня (@bot_username) или ответьте на моё сообщение\n\n"
            "⚙️ Команды:\n"
            "/start - Начать работу сботом\n"
            "/help - Показать эту справку\n\n"
            "🧠 Я использую бесплатную языковую модель для общения на русском языке.\n"
            "🔒 Ваши сообщения обрабатываются конфиденциально."
        )
        await update.message.reply_text(help_text)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений"""
        try:
            message = update.message
            user_id = message.from_user.id
            chat_id = message.chat_id
            user_text = message.text
            
            # Определяем, нужно ли отвечать в группе
            should_respond = self.should_respond_in_group(message)
            
            if not should_respond:
                return
            
            # Показываем статус Сан Саныча СРАЗУ
            thinking_message = await message.reply_text("😎 Сан Саныч думает...")
            
            # Инициализируем модель при первом обращении (после показа статуса)
            if not self.ai_model.initialized:
                print("🔄 Первый запрос - инициализация ИИ модели...")
                await self.ai_model.initialize()
            
            # Показываем статус "печатает..."
            await context.bot.send_chat_action(
                chat_id=chat_id, 
                action=ChatAction.TYPING
            )
            
            # Получаем контекст разговора
            conversation_context = self.get_conversation_context(message)
            
            # Генерируем ответ с помощью ИИ
            ai_response = await self.ai_model.generate_response(
                user_text, 
                conversation_context,
                user_id
            )
            
            # Удаляем сообщение о размышлении и отправляем ответ
            await thinking_message.delete()
            
            if ai_response:
                await message.reply_text(ai_response)
            else:
                await message.reply_text(
                    "🤔 Извините, я не смог обработать ваш запрос. Попробуйте переформулировать."
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            # Удаляем сообщение о размышлении при ошибке
            try:
                await thinking_message.delete()
            except:
                pass
            await message.reply_text(
                "⚠️ Произошла ошибка при обработке сообщения. Попробуйте позже."
            )

    def should_respond_in_group(self, message):
        """Определяет, нужно ли отвечать в групповом чате"""
        # В личных чатах всегда отвечаем
        if message.chat.type == 'private':
            return True
        
        # В группах отвечаем если:
        # 1. Бот упомянут в сообщении
        # 2. Сообщение является ответом на сообщение бота
        bot_username = self.application.bot.username
        
        # Проверяем упоминание
        if f"@{bot_username}" in message.text:
            return True
            
        # Проверяем ответ на сообщение бота
        if (message.reply_to_message and 
            message.reply_to_message.from_user.id == self.application.bot.id):
            return True
            
        return False

    def get_conversation_context(self, message):
        """Получает контекст разговора для лучших ответов"""
        context = []
        
        # Добавляем информацию о типе чата
        if message.chat.type == 'private':
            context.append("Личный диалог")
        else:
            context.append("Групповой чат")
        
        # Добавляем контекст ответа если есть
        if message.reply_to_message:
            replied_text = message.reply_to_message.text
            if replied_text:
                context.append(f"Ответ на: {replied_text[:100]}")
        
        return " | ".join(context) if context else ""

    def run(self):
        """Запуск бота"""
        print("🚀 Бот готов к работе!")
        self.application.run_polling(
            drop_pending_updates=True,
            allowed_updates=Update.ALL_TYPES
        )
