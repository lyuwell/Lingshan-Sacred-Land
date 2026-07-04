"""
Edge-TTS 语音合成 — 小和尚双音色 + 全语言自动适配
支持 rate(语速) / pitch(音调) / volume(音量) 自定义
"""
import os
import re
import uuid
import edge_tts
from config import TTS_OUTPUT_DIR, TTS_VOICE_PRESETS, TTS_DEFAULT_PRESET

os.makedirs(TTS_OUTPUT_DIR, exist_ok=True)

# ── 全语言音色映射（非中文场景用）─────────
VOICE_MAP = {
    "zh": "zh-CN-YunxiNeural",
    "ja": "ja-JP-NanamiNeural",
    "ko": "ko-KR-SunHiNeural",
    "en": "en-US-JennyNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "es": "es-ES-ElviraNeural",
    "it": "it-IT-ElsaNeural",
    "pt": "pt-BR-FranciscaNeural",
    "ru": "ru-RU-SvetlanaNeural",
    "th": "th-TH-PremwadeeNeural",
    "vi": "vi-VN-HoaiMyNeural",
    "ar": "ar-SA-ZariyahNeural",
    "hi": "hi-IN-SwaraNeural",
    "ta": "ta-IN-PallaviNeural",
    "ko": "ko-KR-SunHiNeural",
    "ja": "ja-JP-NanamiNeural",
}
VOICE_DEFAULT = "en-US-JennyNeural"

# ── Unicode 语种检测 ─────────────────────
UNICODE_LANG_MAP = [
    (r'[一-鿿]', "zh"),
    (r'[぀-ゟ゠-ヿ]', "ja"),
    (r'[가-힯]', "ko"),
    (r'[Ё-ӹ]', "ru"),
    (r'[ऀ-ॿ]', "hi"),
    (r'[ఀ-౿]', "te"),
    (r'[௦-௿]', "ta"),
    (r'[฀-๿]', "th"),
    (r'[؀-ۿ]', "ar"),
    (r'[֐-׿]', "he"),
]


async def text_to_speech(text: str, preset: str = None, lang: str = None) -> str:
    """
    文字转语音，返回音频文件URL

    Args:
        text: 要合成的文字（已去除表情标签）
        preset: 音色预设名 young_monk / teen_monk，不传用默认
        lang: 语言代码，非中文时自动匹配对应语言音色

    Returns:
        str: 音频文件相对URL
    """
    # 1. 选择音色预设
    voice, rate, pitch, volume = _get_preset_params(preset, text, lang)

    # 2. 生成文件名
    filename = f"tts_{uuid.uuid4().hex[:12]}.mp3"
    filepath = os.path.join(TTS_OUTPUT_DIR, filename)

    # 3. Edge-TTS 合成（传入 rate/pitch/volume）
    try:
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=rate,
            pitch=pitch,
            volume=volume,
        )
        await communicate.save(filepath)

        # 检查生成的文件是否有效
        if os.path.getsize(filepath) == 0:
            os.remove(filepath)
            raise RuntimeError("TTS 生成空文件")
    except Exception as e:
        # Edge-TTS 失败时重试一次（不用 rate/pitch 参数）
        import logging
        logging.getLogger(__name__).warning(f"TTS 首次失败: {e}，重试中...")
        try:
            communicate = edge_tts.Communicate(text=text, voice=voice)
            await communicate.save(filepath)
        except Exception as e2:
            # 彻底失败，返回空字符串
            logging.getLogger(__name__).error(f"TTS 彻底失败: {e2}")
            if os.path.exists(filepath):
                os.remove(filepath)
            return ""

    return f"/static/audio/{filename}"


def _get_preset_params(preset: str, text: str, lang: str) -> tuple:
    """
    始终使用幼年小沙弥音色，无视语言
    Returns: (voice, rate, pitch, volume)
    """
    preset = preset or TTS_DEFAULT_PRESET
    if preset in TTS_VOICE_PRESETS:
        p = TTS_VOICE_PRESETS[preset]
        return (p["voice"], p["rate"], p["pitch"], p["volume"])
    # 兜底
    return ("zh-CN-YunxiaNeural", "-22%", "+14Hz", "+5%")


def _detect_lang(text: str) -> str:
    """根据 Unicode 字符集检测语言"""
    for pattern, lang_code in UNICODE_LANG_MAP:
        if re.search(pattern, text):
            return lang_code
    return "en"


def detect_language(text: str) -> str:
    """检测文字语种"""
    return _detect_lang(text)


def get_available_voices():
    """获取可用音色预设列表（管理后台下拉框用）"""
    return [
        {
            "id": preset_id,
            "name": p["name"],
            "description": p.get("description", p["name"]),
            "voice": p["voice"],
            "rate": p["rate"],
            "pitch": p["pitch"],
        }
        for preset_id, p in TTS_VOICE_PRESETS.items()
    ]


def get_all_language_voices():
    """获取全部语言音色"""
    return [{"lang": lang, "voice": voice} for lang, voice in sorted(VOICE_MAP.items())]


async def text_to_speech_multilang(text: str, lang: str = "zh") -> str:
    """按指定语言代码合成语音"""
    return await text_to_speech(text, lang=lang)
