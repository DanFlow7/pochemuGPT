# Overview

This is a Russian-language Telegram bot "Сан Саныч" integrated with SberBank AI language models for natural conversation. The bot utilizes free Russian language models to provide intelligent responses, with support for context memory, self-learning, and conversation continuity. The system features custom thinking status display and is designed to run continuously with automatic restart functionality and health monitoring endpoints.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Components

**Bot Framework**: Built using python-telegram-bot library for handling Telegram API interactions, with asynchronous command and message handlers for responsive user interaction.

**AI Integration**: Utilizes free SberBank AI model (sberbank-ai/rugpt3small_based_on_gpt2) through Hugging Face transformers library. The AI model features adaptive response length, intelligent filtering of nonsensical output, and custom parameters for high-quality Russian responses without token requirements.

**Context Management & Self-Learning**: Implements advanced conversation memory by storing user contexts with extended message history (up to 10 messages) and user style learning. The bot adapts to individual communication styles (friendly, polite, energetic) and provides contextually appropriate responses.

**Configuration System**: Centralized configuration management through environment variables with fallback defaults, supporting model selection, response parameters, and system settings.

**Process Management**: Automatic restart scheduling every 1199 minutes (19 hours 59 minutes) to prevent memory leaks and ensure continuous operation.

**Health Monitoring**: Flask-based keep-alive server providing ping and health check endpoints for service monitoring and uptime verification. Custom thinking status displays "😎 Сан Саныч думает..." to users during AI processing.

## Design Patterns

**Asynchronous Processing**: The bot uses async/await patterns for non-blocking AI model operations and Telegram API calls. Features intelligent response filtering to prevent nonsensical outputs while maintaining detailed, contextual responses.

**Modular Architecture**: Clear separation of concerns with dedicated modules for bot logic, AI model handling, configuration, and health monitoring.

**Graceful Degradation**: Advanced error handling and logging mechanisms to maintain service availability during AI model failures or API issues. Includes fallback responses and smart content filtering to ensure quality output.

# External Dependencies

**Telegram Bot API**: Primary interface for receiving and sending messages through the Telegram platform.

**Hugging Face Transformers**: Core AI functionality using pre-trained Russian language models for text generation and conversation.

**PyTorch**: Backend framework for running transformer models and neural network computations.

**Flask**: Lightweight web server for health monitoring and keep-alive functionality.

**Python Libraries**: 
- python-telegram-bot for Telegram integration
- transformers for AI model handling
- schedule for automated restart functionality
- python-dotenv for environment variable management

**Model Dependencies**: Supports multiple Russian language models from Hugging Face Hub including Microsoft DialoGPT, Sberbank AI models, and AI Forever implementations.