"""
应用配置中心
所有密钥存放在 .env 文件，不上传 Git
"""
import os
import certifi
from pathlib import Path

# ── 加载 .env 文件 ──────────────────────
_env_path = Path(__file__).parent / '.env'
if _env_path.exists():
    with open(_env_path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, _, value = line.partition('=')
                os.environ.setdefault(key.strip(), value.strip())
    print(f'[OK] Loaded .env from {_env_path}')

# ── SSL 证书（Windows Python 可能缺少系统 CA）──
CA_BUNDLE = certifi.where()

# ── 服务地址 ────────────────────────────
# AnythingLLM（你的知识库问答服务）
ANYTHING_LLM_BASE_URL = os.getenv("ANYTHING_LLM_URL", "http://localhost:3001")
ANYTHING_LLM_API_KEY = os.getenv("ANYTHING_LLM_API_KEY", "")
ANYTHING_LLM_WORKSPACE = os.getenv("ANYTHING_LLM_WORKSPACE", "scenic")  # workspace名称

# Ollama（多模态大模型 — 离线备用）
OLLAMA_BASE_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_VISION_MODEL = os.getenv("OLLAMA_VISION_MODEL", "qwen2.5-vl:7b")

# ── 视觉云端API（拍照识景，主路）─────────
# 通义千问VL，OpenAI兼容格式
VISION_CLOUD_API_KEY = os.getenv("VISION_CLOUD_API_KEY", "")
VISION_CLOUD_API_BASE = os.getenv("VISION_CLOUD_API_BASE", "https://api.xiaomimimo.com/v1")
VISION_CLOUD_MODEL = os.getenv("VISION_CLOUD_MODEL", "qwen-vl-plus")
VISION_TIMEOUT = int(os.getenv("VISION_TIMEOUT", "8"))                # 视觉识别稍慢

# ── 云端API备份 ───────────────────────────
# 当 AnythingLLM 不可用时自动切换
# 支持任何 OpenAI 兼容的 API（DeepSeek / 通义千问 / OpenAI 等）
CLOUD_API_KEY = os.getenv("CLOUD_API_KEY", "")
CLOUD_API_BASE = os.getenv("CLOUD_API_BASE", "https://api.deepseek.com/v1")  # API地址
CLOUD_API_MODEL = os.getenv("CLOUD_API_MODEL", "deepseek-chat")              # 模型名
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))        # 超时秒数
LLM_FALLBACK_ENABLED = os.getenv("LLM_FALLBACK_ENABLED", "true") == "true"   # 是否启用自动切换

# ── TTS 配置 ────────────────────────────
TTS_OUTPUT_DIR = "static/audio"      # 语音文件存储

# ── 角色匹配音色预设 ─────────────────
TTS_VOICE_PRESETS = {
    "natori": {   # Natori 西装成年男 → 云扬：成熟稳重男声
        "voice": "zh-CN-YunyangNeural",
        "rate": "-10%",
        "pitch": "+0Hz",
        "volume": "+0%",
        "name": "云扬 · 成熟男声",
    },
    "haruto": {   # Haruto 男孩 → 云夏：年轻活泼男声
        "voice": "zh-CN-YunxiaNeural",
        "rate": "-5%",
        "pitch": "+8Hz",
        "volume": "+5%",
        "name": "云夏 · 少年男声",
    },
    "senko": {    # Senko 千鹤和风 → 晓伊：知性女声
        "voice": "zh-CN-XiaoyiNeural",
        "rate": "-10%",
        "pitch": "+2Hz",
        "volume": "+0%",
        "name": "晓伊 · 知性女声",
    },
    "pio": {      # Pio 活泼偶像 → 晓晓：活泼少女
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "-5%",
        "pitch": "+10Hz",
        "volume": "+8%",
        "name": "晓晓 · 活泼女声",
    },
    "shizuku": {  # Shizuku 文静少女 → 云希：温暖中性
        "voice": "zh-CN-YunxiNeural",
        "rate": "-15%",
        "pitch": "-3Hz",
        "volume": "+0%",
        "name": "云希 · 温暖声线",
    },
    "young_monk": {  # 幼年小沙弥 — 兼容旧版
        "voice": "zh-CN-YunxiaNeural",
        "rate": "-22%",
        "pitch": "+14Hz",
        "volume": "+5%",
        "name": "幼年小沙弥",
    },
}
TTS_DEFAULT_PRESET = "natori"

# ── 应用配置 ────────────────────────────
APP_HOST = "0.0.0.0"
APP_PORT = 8000
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
DATABASE_URL = f"sqlite+aiosqlite:///{os.path.dirname(__file__)}/data.db"

# ── 表情映射 ────────────────────────────
EMOTIONS_ZH = ["微笑", "开心", "热情", "惊讶", "严肃", "遗憾", "正常"]
EMOTIONS_EN = ["smile", "happy", "enthusiastic", "surprised", "serious", "regret", "neutral"]
EMOTION_DEFAULT = "正常"

# 中英文表情互查
EMOTION_MAP = {
    "微笑": "smile", "开心": "happy", "热情": "enthusiastic",
    "惊讶": "surprised", "严肃": "serious", "遗憾": "regret", "正常": "neutral",
    "smile": "微笑", "happy": "开心", "enthusiastic": "热情",
    "surprised": "惊讶", "serious": "严肃", "regret": "遗憾", "neutral": "正常",
}
ALL_EMOTION_TAGS = EMOTIONS_ZH + EMOTIONS_EN

# ── 情感分析 ────────────────────────────
# 表情 → 积极/中性/消极
EMOTION_SENTIMENT_MAP = {
    "微笑": "positive", "开心": "positive", "热情": "positive",
    "惊讶": "neutral",
    "严肃": "negative", "遗憾": "negative",
    "正常": "neutral",
    "smile": "positive", "happy": "positive", "enthusiastic": "positive",
    "surprised": "neutral",
    "serious": "negative", "regret": "negative",
    "neutral": "neutral"
}
