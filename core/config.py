"""
Configuration for OpenClip
"""
import os

# LLM Providers
DEFAULT_LLM_PROVIDER = "volcengine"  # 改为默认火山引擎

# API Key Environment Variables
API_KEY_ENV_VARS = {
    "qwen": "QWEN_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "volcengine": "VOLCENGINE_API_KEY",  # 添加火山引擎
}

# API Base URLs
API_BASE_URLS = {
    "qwen": "https://dashscope.aliyuncs.com/api/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "volcengine": "https://ark.cn-beijing.volces.com/api/v3",  # 添加火山引擎
}

# Default Models
# 注意：火山引擎需要先在控制台创建推理接入点
# 模型格式应为 endpoint-xxx 或您在控制台创建的接入点ID
DEFAULT_MODELS = {
    "qwen": "qwen-max",
    "openrouter": "openai/gpt-4o-mini",
    "volcengine": "doubao-pro-32k",  # 请替换为您的推理接入点ID
}

# Whisper Settings
WHISPER_MODEL = "base"
MAX_DURATION_MINUTES = 20

# Clip Generation
MAX_CLIPS = 5
DEFAULT_TITLE_STYLE = "fire_flame"

# Processing Options
SKIP_DOWNLOAD = False
SKIP_TRANSCRIPT = False

# Video Download
BROWSER_COOKIES = "firefox"  # 浏览器 Cookie 用于下载

# Output
DEFAULT_OUTPUT_DIR = "processed_videos"