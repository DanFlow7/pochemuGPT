#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для работы с ИИ моделью на русском языке
"""

import os
import torch
import asyncio
import logging
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    pipeline
)
from config import Config

logger = logging.getLogger(__name__)

class AIModel:
    def __init__(self):
        self.config = Config()
        self.tokenizer = None
        self.model = None
        self.generator = None
        self.initialized = False
        
        # Контекст пользователей (улучшенная память для самообучения)
        self.user_contexts = {}
        self.user_learning_data = {}  # Для накопления знаний о пользователях
        self.max_context_length = 10  # Увеличиваем память
        self.conversation_styles = {}  # Стиль общения каждого пользователя

    async def initialize(self):
        """Асинхронная инициализация модели"""
        if self.initialized:
            return
            
        try:
            print("🔄 Загрузка русскоязычной ИИ модели...")
            
            # Используем бесплатную русскоязычную модель
            model_name = self.config.AI_MODEL_NAME
            
            # Загружаем токенизатор
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True,
                pad_token='<pad>'
            )
            
            # Загружаем модель
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                trust_remote_code=True,
                torch_dtype=torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            # Создаем генератор текста
            self.generator = pipeline(
                'text-generation',
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if torch.cuda.is_available() else -1,
                do_sample=True,
                temperature=0.8,
                top_p=0.9,
                repetition_penalty=1.1
            )
            
            self.initialized = True
            print("✅ ИИ модель успешно загружена!")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации модели: {e}")
            print(f"❌ Ошибка загрузки модели: {e}")
            # Fallback на простые ответы
            self.initialized = False

    async def generate_response(self, user_input, context="", user_id=None):
        """Генерирует ответ на основе входного текста"""
        try:
            # Если модель не инициализирована, используем fallback
            if not self.initialized:
                return self.get_fallback_response(user_input)
            
            # Обновляем контекст пользователя
            self.update_user_context(user_id, user_input)
            
            # Формируем промт для модели
            prompt = self.build_prompt(user_input, context, user_id)
            
            # Генерируем ответ
            response = await self.generate_text(prompt)
            
            # Обновляем контекст ответом
            if user_id and response:
                self.update_user_context(user_id, f"Бот: {response}")
            
            return response
            
        except Exception as e:
            logger.error(f"Ошибка генерации ответа: {e}")
            return self.get_fallback_response(user_input)

    def build_prompt(self, user_input, context, user_id):
        """Строит улучшенный промт для более осмысленных ответов"""
        prompt_parts = []
        
        # Четкая инструкция для качественных ответов
        base_instruction = "Ты умный помощник, который дает содержательные и осмысленные ответы на русском языке. Не выдумывай статистику и цифры. Отвечай развернуто, но по делу, как знающий человек."
        
        # Учитываем стиль пользователя
        if user_id and user_id in self.user_learning_data:
            user_style = self.user_learning_data[user_id]['style']
            if user_style == 'friendly':
                base_instruction += " Будь дружелюбным."
            elif user_style == 'polite':
                base_instruction += " Будь вежливым."
            elif user_style == 'energetic':
                base_instruction += " Будь позитивным."
        
        # Анализируем сложность для конкретной инструкции
        complexity = self.analyze_question_complexity(user_input)
        if complexity == "simple":
            base_instruction += " Ответь кратко, но информативно."
        elif complexity == "complex":
            base_instruction += " Дай развернутый и полезный ответ с объяснениями."
        else:
            base_instruction += " Дай содержательный ответ по теме."
            
        prompt_parts.append(base_instruction)
        
        # Добавляем только нужный контекст
        if user_id and user_id in self.user_contexts and len(self.user_contexts[user_id]) > 0:
            last_messages = self.user_contexts[user_id][-2:]  # Только последние 2 сообщения
            if last_messages:
                prompt_parts.append(f"Контекст: {' '.join(last_messages)}")
        
        # Текущий вопрос
        prompt_parts.append(f"Вопрос: {user_input}")
        prompt_parts.append("Ответ:")
        
        return "\n".join(prompt_parts)

    async def generate_text(self, prompt):
        """Асинхронная генерация текста"""
        try:
            # Запускаем генерацию в отдельном потоке
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._generate_sync, prompt)
            return result
            
        except Exception as e:
            logger.error(f"Ошибка генерации текста: {e}")
            return None

    def _generate_sync(self, prompt):
        """Синхронная генерация текста"""
        try:
            # Адаптивная длина ответа в зависимости от вопроса
            question_complexity = self.analyze_question_complexity(prompt)
            
            # Определяем длину ответа - теперь более развернуто
            if question_complexity == "simple":
                max_new_tokens = 40  # Короткий, но содержательный ответ
            elif question_complexity == "medium":
                max_new_tokens = 120  # Средний развернутый ответ
            else:
                max_new_tokens = 200  # Полноценный развернутый ответ
            
            # Улучшенные параметры для более осмысленных ответов
            outputs = self.generator(
                prompt,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.7,  # Понижаем для более предсказуемых ответов
                top_p=0.9,        # Повышаем для лучшего качества
                top_k=50,         # Ограничиваем выбор токенов
                repetition_penalty=1.2,  # Увеличиваем против повторов
                length_penalty=1.0,      # Поощряем краткость
                early_stopping=True,     # Останавливаем при логическом завершении
                num_return_sequences=1,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )
            
            generated_text = outputs[0]['generated_text']
            
            # Извлекаем только ответ ассистента
            if "Ассистент:" in generated_text:
                response = generated_text.split("Ассистент:")[-1].strip()
            else:
                response = generated_text[len(prompt):].strip()
            
            # Очистка ответа
            response = self.clean_response(response)
            
            return response if response else None
            
        except Exception as e:
            logger.error(f"Ошибка синхронной генерации: {e}")
            return None

    def clean_response(self, response):
        """Тщательно очищает ответ от бреда и улучшает качество"""
        if not response:
            return ""
        
        # Убираем лишние символы и пробелы
        response = response.strip()
        
        # Убираем служебные метки и повторы
        unwanted_patterns = [
            'Пользователь:', 'Ассистент:', 'User:', 'Assistant:', 'Ответ:',
            'Вопрос:', 'Контекст:', 'История:', 'Ситуация:'
        ]
        
        lines = response.split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            # Пропускаем пустые строки и служебные метки
            if not line or any(pattern in line for pattern in unwanted_patterns):
                continue
            # Пропускаем строки с явным бредом или числами без контекста
            if self.is_nonsense_line(line):
                continue
            clean_lines.append(line)
        
        if not clean_lines:
            return "Извините, не могу сформулировать хороший ответ."
        
        # Собираем развернутый, но осмысленный ответ
        cleaned_response = '\n'.join(clean_lines).strip()
        
        # Убираем слишком длинные бессмысленные части, но сохраняем содержательные
        sentences = cleaned_response.split('. ')
        final_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            # Добавляем предложение, если оно осмысленное
            if not self.is_nonsense_line(sentence) and len(sentence) > 10:
                final_sentences.append(sentence)
            # Ограничиваем количество предложений для разумной длины
            if len(final_sentences) >= 4:
                break
        
        if final_sentences:
            cleaned_response = '. '.join(final_sentences)
            if not cleaned_response.endswith(('.', '!', '?')):
                cleaned_response += '.'
        else:
            cleaned_response = "Понял вас."
        
        return cleaned_response
    
    def is_nonsense_line(self, line):
        """Проверяет строку на бредовость"""
        # Слишком много цифр подряд
        if len([c for c in line if c.isdigit()]) > len(line) * 0.3:
            return True
        # Слишком много символов подряд
        if any(char * 3 in line for char in 'abcdefghijklmnopqrstuvwxyz'):
            return True
        # Бессмысленные фразы и выдуманная статистика
        nonsense_phrases = [
            'по статистике', 'согласно исследованиям', 'по данным', 
            'показывают исследования', 'ученые установили',
            '99%', '95%', '90%', '80%', '75%', '70%'
        ]
        if any(phrase in line.lower() for phrase in nonsense_phrases):
            return True
        # Проверяем на странные числовые комбинации
        import re
        if re.search(r'\d+[.,]\d+%|\d+\s*из\s*\d+', line):
            return True
        return False

    def analyze_question_complexity(self, text):
        """Анализирует сложность вопроса для адаптации длины ответа"""
        if not text:
            return "simple"
            
        # Простые вопросы - односложные ответы
        simple_patterns = ["да", "нет", "привет", "пока", "спасибо", "ок", "хорошо"]
        if any(pattern in text.lower() for pattern in simple_patterns):
            return "simple"
            
        # Средние вопросы
        if len(text.split()) < 10 and "?" in text:
            return "medium"
            
        # Сложные вопросы - развернутые ответы
        complex_patterns = ["расскажи", "объясни", "как думаешь", "что такое", "почему"]
        if any(pattern in text.lower() for pattern in complex_patterns) or len(text.split()) > 15:
            return "complex"
            
        return "medium"
    
    def update_user_context(self, user_id, message):
        """Обновляет контекст пользователя с самообучением"""
        if not user_id:
            return
            
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = []
            self.user_learning_data[user_id] = {'topics': {}, 'style': 'neutral'}
        
        # Добавляем сообщение в контекст
        self.user_contexts[user_id].append(message)
        
        # Анализируем стиль общения пользователя для самообучения
        if not message.startswith("Бот:"):
            self.learn_user_style(user_id, message)
        
        # Ограничиваем размер контекста
        if len(self.user_contexts[user_id]) > self.max_context_length:
            self.user_contexts[user_id] = self.user_contexts[user_id][-self.max_context_length:]
    
    def learn_user_style(self, user_id, message):
        """Анализирует и запоминает стиль общения пользователя"""
        if user_id not in self.user_learning_data:
            return
            
        # Определяем стиль общения
        if any(word in message.lower() for word in ['привет', 'здорово', 'классно']):
            self.user_learning_data[user_id]['style'] = 'friendly'
        elif any(word in message.lower() for word in ['пожалуйста', 'спасибо', 'извините']):
            self.user_learning_data[user_id]['style'] = 'polite'
        elif len([word for word in message.split() if word.isupper()]) > 1:
            self.user_learning_data[user_id]['style'] = 'energetic'

    def get_fallback_response(self, user_input):
        """Возвращает простой ответ когда модель недоступна"""
        fallback_responses = [
            "Понимаю ваш вопрос, но сейчас у меня технические сложности с ИИ моделью. Попробуйте позже.",
            "Извините, ИИ модель временно недоступна. Пожалуйста, повторите запрос через некоторое время.",
            "Сейчас у меня проблемы с обработкой запросов. Попробуйте переформулировать вопрос или подождите немного."
        ]
        
        # Простая логика выбора ответа на основе длины входного текста
        response_index = len(user_input) % len(fallback_responses)
        return fallback_responses[response_index]
