"""
拍照识景 — 双路智能切换
通义千问VL云端 (主) → 超时/失败自动切 → Ollama本地 (备)
"""
import json
import logging
import httpx
from config import (
    OLLAMA_BASE_URL, OLLAMA_VISION_MODEL,
    VISION_CLOUD_API_KEY, VISION_CLOUD_API_BASE, VISION_CLOUD_MODEL,
    VISION_TIMEOUT, CA_BUNDLE,
)

logger = logging.getLogger(__name__)

# 两路共用的提示词
VISION_PROMPT = """你是一个景区导览AI助手。请仔细观察这张照片，判断它是否是某个旅游景点的场景。

如果是景点：
1. 识别出这是什么景点（或什么类型的景观，如古建筑、自然山水、园林等）
2. 简要描述你看到的景色特点（50字以内）
3. 用中文回答

请按以下JSON格式回复：
{
  "is_scenic": true,
  "spot_name": "景点名称",
  "category": "自然风光/历史遗迹/文化体验/休闲娱乐/其他",
  "description": "简要描述",
  "confidence": "高/中/低"
}

如果不是景点或无法识别，返回：
{
  "is_scenic": false,
  "spot_name": "",
  "category": "",
  "description": "抱歉，我无法识别这张照片中的景点，请换个角度再拍一张试试。",
  "confidence": "低"
}
"""


# ═══════════════════════════════════════════
#  智能路由入口 — main.py 只调这个
# ═══════════════════════════════════════════

async def recognize_spot(image_base64: str) -> dict:
    """
    拍照识景 — 云端优先，本地兜底

    Returns:
        dict: {is_scenic, spot_name, category, description, confidence}
    """
    # 1. 先走云端（识别准、快）
    if VISION_CLOUD_API_KEY:
        try:
            result = await _recognize_cloud(image_base64)
            if result.get("is_scenic") is not None:
                return result
        except Exception as e:
            logger.warning(f"云端视觉不可用: {e}")

    # 2. 云端挂了，切本地 Ollama（离线可用）
    try:
        result = await _recognize_ollama(image_base64)
        return result
    except Exception as e:
        logger.error(f"本地视觉也不可用: {e}")

    # 3. 全挂
    return {
        "is_scenic": False,
        "spot_name": "",
        "category": "",
        "description": "视觉服务暂时不可用，请稍后再试。",
        "confidence": "低"
    }


# ═══════════════════════════════════════════
#  云端：通义千问 VL（OpenAI 兼容格式）
# ═══════════════════════════════════════════

async def _recognize_cloud(image_base64: str) -> dict:
    """调用通义千问VL云端API"""
    url = f"{VISION_CLOUD_API_BASE}/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {VISION_CLOUD_API_KEY}",
    }

    # OpenAI兼容格式的视觉请求
    payload = {
        "model": VISION_CLOUD_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": VISION_PROMPT},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}},
                ]
            }
        ],
        "temperature": 0.3,
        "max_tokens": 300,
    }

    async with httpx.AsyncClient(timeout=VISION_TIMEOUT, verify=CA_BUNDLE) as client:
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        response_text = data["choices"][0]["message"]["content"]

        return _parse_json_response(response_text)


# ═══════════════════════════════════════════
#  本地：Ollama qwen2.5-vl
# ═══════════════════════════════════════════

async def _recognize_ollama(image_base64: str) -> dict:
    """调用 Ollama 本地视觉模型"""
    url = f"{OLLAMA_BASE_URL}/api/generate"

    payload = {
        "model": OLLAMA_VISION_MODEL,
        "prompt": VISION_PROMPT,
        "images": [image_base64],
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_predict": 300,
        }
    }

    async with httpx.AsyncClient(timeout=VISION_TIMEOUT, verify=CA_BUNDLE) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        response_text = data.get("response", "")

        return _parse_json_response(response_text)


# ═══════════════════════════════════════════
#  通用：从模型回复中提取JSON
# ═══════════════════════════════════════════

def _parse_json_response(text: str) -> dict:
    """从模型回复中提取JSON对象"""
    json_start = text.find("{")
    json_end = text.rfind("}") + 1

    if json_start >= 0 and json_end > json_start:
        try:
            return json.loads(text[json_start:json_end])
        except json.JSONDecodeError:
            pass

    return {
        "is_scenic": False,
        "spot_name": "",
        "category": "",
        "description": "识别失败，请重试",
        "confidence": "低"
    }
