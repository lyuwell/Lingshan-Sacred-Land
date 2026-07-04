"""
游客感受度报告服务
分析交互记录，生成游客关注点、情感趋势、服务建议
"""
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, and_
from models import Interaction, FAQStats
from services.emotion_parser import batch_analyze_sentiment, get_sentiment


async def get_sentiment_report(db: AsyncSession, period: str = "week") -> dict:
    """
    生成游客情感趋势报告

    Args:
        period: day / week / month
    """
    now = datetime.now()

    # 计算时间范围
    if period == "day":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        group_format = "%H:00"
    elif period == "month":
        start = now - timedelta(days=30)
        group_format = "%Y-%m-%d"
    else:  # week (default)
        start = now - timedelta(days=7)
        group_format = "%Y-%m-%d"

    # 查询时间范围内的交互
    stmt = select(Interaction).where(
        and_(Interaction.created_at >= start, Interaction.created_at <= now)
    ).order_by(Interaction.created_at)
    result = await db.execute(stmt)
    interactions = result.scalars().all()

    # 总体情感分析
    sentiment_data = batch_analyze_sentiment(interactions)

    # 按日期分组趋势
    trend_map = {}
    for item in interactions:
        date_key = item.created_at.strftime(group_format)
        if date_key not in trend_map:
            trend_map[date_key] = {"positive": 0, "neutral": 0, "negative": 0, "total": 0}
        sentiment = get_sentiment(item.emotion)
        trend_map[date_key][sentiment] += 1
        trend_map[date_key]["total"] += 1

    trend_data = []
    for date_key in sorted(trend_map.keys()):
        d = trend_map[date_key]
        trend_data.append({
            "date": date_key,
            "positive": d["positive"],
            "neutral": d["neutral"],
            "negative": d["negative"],
            "total": d["total"],
            "positive_ratio": round(d["positive"] / d["total"], 2) if d["total"] > 0 else 0,
        })

    return {
        "period": period,
        "total_interactions": sentiment_data["total"],
        "positive_ratio": sentiment_data["positive_ratio"],
        "neutral_ratio": round(sentiment_data["neutral"] / sentiment_data["total"], 3) if sentiment_data["total"] else 0,
        "negative_ratio": round(sentiment_data["negative"] / sentiment_data["total"], 3) if sentiment_data["total"] else 0,
        "emotion_distribution": sentiment_data["emotion_distribution"],
        "trend_data": trend_data,
    }


async def get_attention_report(db: AsyncSession, period: str = "week") -> dict:
    """
    游客关注点分析报告
    分析FAQ热点、问题类别分布
    """
    # 热门问题 TOP 10
    stmt = select(FAQStats).order_by(FAQStats.count.desc()).limit(10)
    result = await db.execute(stmt)
    top_faqs = result.scalars().all()

    top_questions = [
        {"question": f.question, "count": f.count, "category": f.category or "未分类"}
        for f in top_faqs
    ]

    # 类别分布
    category_stmt = select(FAQStats.category, func.sum(FAQStats.count).label("total_count"))\
        .group_by(FAQStats.category).order_by(func.sum(FAQStats.count).desc())
    result = await db.execute(category_stmt)
    category_rows = result.all()

    top_categories = [
        {"category": row[0] or "未分类", "count": row[1]}
        for row in category_rows if row[0]
    ]

    # 分析高频关键词，建议补充知识库
    suggested_topics = _generate_topic_suggestions(top_questions, top_categories)

    return {
        "period": period,
        "top_questions": top_questions,
        "top_categories": top_categories,
        "suggested_topics": suggested_topics,
    }


async def get_service_suggestions(db: AsyncSession) -> dict:
    """
    生成服务改进建议
    基于情感趋势、高频负面问题等
    """
    suggestions = []

    # 1. 检查近期负面情感比例
    week_start = datetime.now() - timedelta(days=7)
    stmt = select(Interaction).where(Interaction.created_at >= week_start)
    result = await db.execute(stmt)
    week_interactions = result.scalars().all()

    if week_interactions:
        sentiment_data = batch_analyze_sentiment(week_interactions)
        if sentiment_data["negative_ratio"] > 0.2:
            suggestions.append({
                "type": "服务质量",
                "content": "近一周游客负面情绪占比超过20%，建议检查回答质量、补充不准确的知识库内容",
                "priority": "高"
            })

    # 2. 检查高频但未覆盖的问题
    stmt = select(FAQStats).order_by(FAQStats.count.desc()).limit(20)
    result = await db.execute(stmt)
    top_faqs = result.scalars().all()
    for faq in top_faqs[:5]:
        if faq.count > 10:
            suggestions.append({
                "type": "知识库",
                "content": f"问题「{faq.question[:30]}...」被问了{faq.count}次，建议优化该问题的标准答案",
                "priority": "中"
            })

    # 3. 情感分布异常检查
    if sentiment_data.get("emotion_distribution"):
        dist = sentiment_data["emotion_distribution"]
        if dist.get("遗憾", 0) > dist.get("正常", 0):
            suggestions.append({
                "type": "交互体验",
                "content": "游客遗憾情绪出现频繁，建议增加互动性和趣味性内容，改善游客体验",
                "priority": "中"
            })

    if not suggestions:
        suggestions.append({
            "type": "综合",
            "content": "当前各项指标正常，服务运行良好。建议持续关注知识库内容更新和热门问题变化。",
            "priority": "低"
        })

    return {
        "suggestions": suggestions,
        "generated_at": datetime.now().isoformat()
    }


def _generate_topic_suggestions(top_questions: list, top_categories: list) -> list:
    """根据高频问题生成知识库补充建议"""
    suggestions = []
    category_keywords = {
        "历史": ["历史", "年代", "古代", "朝代"],
        "文化": ["文化", "传说", "故事", "民俗"],
        "路线": ["路线", "怎么走", "多远", "多久"],
        "票务": ["票价", "门票", "开放时间", "预约"],
        "餐饮": ["吃的", "餐厅", "美食", "小吃"],
        "住宿": ["住宿", "酒店", "民宿", "住"],
        "交通": ["停车", "公交", "怎么去", "地铁"],
    }

    # 找出覆盖薄弱的类别
    existing_cats = {c["category"] for c in top_categories}
    for cat, keywords in category_keywords.items():
        if cat not in existing_cats:
            suggestions.append(f"建议补充「{cat}」相关知识和FAQ问答对")
        else:
            # 检查该类别下问题是否足够
            cat_count = next((c["count"] for c in top_categories if c["category"] == cat), 0)
            if cat_count < 5:
                suggestions.append(f"「{cat}」类别问题较少，建议增加{cat}相关讲解内容")

    if not suggestions:
        suggestions.append("知识库覆盖度较好，建议定期更新景点信息和活动资讯")

    return suggestions[:5]
