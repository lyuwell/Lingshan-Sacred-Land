"""
数据分析工具
情感趋势、关键词提取等辅助函数
"""
from collections import Counter
from datetime import datetime, timedelta
from typing import List
import re


def detect_sentiment_trend(sentiment_data: List[dict], threshold: float = 0.1) -> str:
    """
    检测情感趋势方向

    Args:
        sentiment_data: 每日情感数据列表
        threshold: 变化阈值

    Returns:
        "上升" / "下降" / "平稳"
    """
    if len(sentiment_data) < 2:
        return "平稳"

    # 简单线性趋势：比较前半段和后半段均值
    mid = len(sentiment_data) // 2
    first_half = sentiment_data[:mid]
    second_half = sentiment_data[mid:]

    def avg_positive(data):
        return sum(d.get("positive_ratio", 0) for d in data) / len(data) if data else 0

    first_avg = avg_positive(first_half)
    second_avg = avg_positive(second_half)

    diff = second_avg - first_avg
    if diff > threshold:
        return "上升"
    elif diff < -threshold:
        return "下降"
    return "平稳"


def extract_keywords(text: str, min_length: int = 2) -> List[str]:
    """
    从文本中提取中文关键词（简易版）
    用于分析游客关注点

    Args:
        text: 输入文本
        min_length: 最小词长

    Returns:
        关键词列表
    """
    # 简单的中文分词思路：提取连续中文字符，按最小长度切分
    chinese_words = re.findall(r'[一-鿿]+', text)
    keywords = []
    for word in chinese_words:
        if len(word) >= min_length:
            keywords.append(word)
            # 也提取双字片段
            for i in range(len(word) - 1):
                segment = word[i:i+2]
                if len(segment) >= min_length:
                    keywords.append(segment)
    return keywords


def aggregate_keywords(questions: List[str], top_k: int = 20) -> List[dict]:
    """
    汇总问题中的高频关键词

    Args:
        questions: 问题文本列表
        top_k: 返回前K个

    Returns:
        [{"word": "景点", "count": 15}, ...]
    """
    counter = Counter()
    for q in questions:
        keywords = extract_keywords(q)
        counter.update(keywords)

    return [{"word": word, "count": count} for word, count in counter.most_common(top_k)]


def fill_missing_dates(trend_data: List[dict], days: int, date_format: str = "%m-%d") -> List[dict]:
    """
    补全缺失日期的数据点

    Args:
        trend_data: 现有数据
        days: 需要覆盖的天数
        date_format: 日期格式

    Returns:
        补全后的数据列表
    """
    existing_dates = {d["date"] for d in trend_data}
    today = datetime.now()
    result = []

    for i in range(days):
        date = today - timedelta(days=days - 1 - i)
        date_str = date.strftime(date_format)
        if date_str in existing_dates:
            result.append(next(d for d in trend_data if d["date"] == date_str))
        else:
            result.append({
                "date": date_str,
                "positive": 0,
                "neutral": 0,
                "negative": 0,
                "total": 0,
                "positive_ratio": 0,
            })

    return result
