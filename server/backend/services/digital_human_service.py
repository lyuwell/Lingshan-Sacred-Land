"""
数字人形象管理服务
管理数字人的外观、服装、声音、人设等配置
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import DigitalHumanConfig
from schemas import (
    AppearanceConfig, VoiceConfig, PersonaConfig,
    DigitalHumanConfigOut, DigitalHumanConfigUpdate
)
from services.tts_service import get_available_voices, get_all_language_voices

# ── 默认配置 ─────────────────────────────
DEFAULT_CONFIG = {
    "appearance": AppearanceConfig().model_dump(),
    "voice": VoiceConfig(tts_preset="natori").model_dump(),
    "persona": PersonaConfig().model_dump(),
}

AVAILABLE_APPEARANCES = [
    {"id": "haru", "name": "春（Haru）", "style": "日系可爱", "clothing_options": ["default", "traditional", "modern"]},
    {"id": "hiyori", "name": "日和（Hiyori）", "style": "温柔知性", "clothing_options": ["default", "traditional", "formal"]},
    {"id": "mao", "name": "猫（Mao）", "style": "活泼俏皮", "clothing_options": ["default", "casual"]},
]


async def get_config(db: AsyncSession) -> DigitalHumanConfigOut:
    """获取当前数字人完整配置"""
    result = {}
    for key in ["appearance", "voice", "persona"]:
        stmt = select(DigitalHumanConfig).where(DigitalHumanConfig.config_key == key)
        row = (await db.execute(stmt)).scalar_one_or_none()

        if row:
            result[key] = row.config_value
        else:
            # 首次访问，写入默认配置
            default = DEFAULT_CONFIG[key]
            new_row = DigitalHumanConfig(config_key=key, config_value=default)
            db.add(new_row)
            result[key] = default

    await db.commit()
    return DigitalHumanConfigOut(
        appearance=AppearanceConfig(**result["appearance"]),
        voice=VoiceConfig(**result["voice"]),
        persona=PersonaConfig(**result["persona"]),
        emotions=["微笑", "开心", "热情", "惊讶", "严肃", "遗憾", "正常"],
    )


async def update_config(db: AsyncSession, update: DigitalHumanConfigUpdate) -> DigitalHumanConfigOut:
    """更新数字人配置"""
    updates = {}
    if update.appearance:
        updates["appearance"] = update.appearance.model_dump()
    if update.voice:
        updates["voice"] = update.voice.model_dump()
    if update.persona:
        updates["persona"] = update.persona.model_dump()

    for key, value in updates.items():
        stmt = select(DigitalHumanConfig).where(DigitalHumanConfig.config_key == key)
        row = (await db.execute(stmt)).scalar_one_or_none()

        if row:
            row.config_value = value
        else:
            db.add(DigitalHumanConfig(config_key=key, config_value=value))

    await db.commit()
    return await get_config(db)


def get_available_profiles() -> dict:
    """获取所有可用的外观和声音选项"""
    return {
        "appearances": AVAILABLE_APPEARANCES,
        "voice_presets": get_available_voices(),       # 小和尚双音色
        "all_voices": get_all_language_voices(),       # 全语言音色
        "emotions": ["微笑", "开心", "热情", "惊讶", "严肃", "遗憾", "正常"],
    }
