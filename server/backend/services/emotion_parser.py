"""
表情标签提取 + 情感分析（中英文双语）
从 LLM 回复中提取 [表情] 标签
"""
import re
from config import ALL_EMOTION_TAGS, EMOTIONS_EN, EMOTION_DEFAULT, EMOTION_MAP, EMOTION_SENTIMENT_MAP


def parse_emotion(text: str, output_lang: str = "zh") -> tuple[str, str]:
    """
    从LLM回复中提取表情标签，返回 (表情, 纯净文字)

    Args:
        text: LLM原始回复，如 "这里很好玩！[热情]" 或 "Amazing! [enthusiastic]"
        output_lang: 输出表情的语言，"zh" 返回中文标签，"en" 返回英文标签

    Returns:
        (emotion, clean_text)
    """
    # 匹配末尾的表情标签（中英文都支持）
    tags_pattern = '|'.join(re.escape(tag) for tag in ALL_EMOTION_TAGS)
    pattern = r'\[(' + tags_pattern + r')\]\s*$'
    match = re.search(pattern, text)

    if match:
        raw_emotion = match.group(0)[1:-1]  # 去掉 []
        clean_text = text[:match.start()].rstrip()

        # 转换成指定语言输出
        if output_lang == "en":
            # 输出英文标签：中文→英文
            emotion = EMOTION_MAP.get(raw_emotion, raw_emotion)
        else:
            # 输出中文标签：保持中文，英文→中文
            if raw_emotion in EMOTIONS_EN:
                emotion = EMOTION_MAP.get(raw_emotion, raw_emotion)
            else:
                emotion = raw_emotion
        return emotion, clean_text

    return EMOTION_DEFAULT, text


def get_sentiment(emotion: str) -> str:
    """
    根据表情标签判断情感倾向

    Args:
        emotion: 表情标签（中文或英文）

    Returns:
        "positive" / "neutral" / "negative"
    """
    return EMOTION_SENTIMENT_MAP.get(emotion, "neutral")


def batch_analyze_sentiment(interactions: list) -> dict:
    """
    批量分析交互记录的情感分布
    """
    total = len(interactions)
    if total == 0:
        return {"total": 0, "positive": 0, "neutral": 0, "negative": 0,
                "positive_ratio": 0, "emotion_distribution": {}}

    sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
    emotion_counts = {}

    for item in interactions:
        emotion = item.emotion if hasattr(item, 'emotion') else item.get('emotion', EMOTION_DEFAULT)
        sentiment = get_sentiment(emotion)
        sentiment_counts[sentiment] += 1
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1

    return {
        "total": total,
        "positive": sentiment_counts["positive"],
        "neutral": sentiment_counts["neutral"],
        "negative": sentiment_counts["negative"],
        "positive_ratio": round(sentiment_counts["positive"] / total, 3),
        "emotion_distribution": emotion_counts
    }
