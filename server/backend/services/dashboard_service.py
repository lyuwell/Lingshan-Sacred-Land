"""
数据大屏服务
提供运营数据聚合查询
"""
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, and_, cast, Date
from models import Interaction, FAQStats


async def get_overview(db: AsyncSession) -> dict:
    """获取数据大屏概览数据"""
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = now - timedelta(days=7)

    # 今日数据
    stmt_today = select(Interaction).where(Interaction.created_at >= today_start)
    result = await db.execute(stmt_today)
    today_interactions = result.scalars().all()

    today_count = len(today_interactions)
    today_visitors = len(set(i.session_id for i in today_interactions if i.session_id))

    # 本周数据
    stmt_week = select(func.count(Interaction.id)).where(Interaction.created_at >= week_start)
    result = await db.execute(stmt_week)
    week_count = result.scalar() or 0

    # 平均响应时间
    stmt_avg_time = select(func.avg(Interaction.response_time_ms))\
        .where(Interaction.created_at >= week_start)
    result = await db.execute(stmt_avg_time)
    avg_response_time = int(result.scalar() or 0)

    # 满意度（积极情感比例）
    positive_count = 0
    total_with_sentiment = 0
    for item in today_interactions:
        if item.sentiment:
            total_with_sentiment += 1
            if item.sentiment == "positive":
                positive_count += 1

    avg_satisfaction = round((positive_count / total_with_sentiment * 100), 1) if total_with_sentiment else 100.0
    positive_ratio = round((positive_count / total_with_sentiment), 3) if total_with_sentiment else 1.0

    return {
        "today_visitors": today_visitors,
        "today_interactions": today_count,
        "week_interactions": week_count,
        "avg_response_time_ms": avg_response_time,
        "avg_satisfaction": avg_satisfaction,
        "positive_ratio": positive_ratio,
    }


async def get_satisfaction_trend(db: AsyncSession, days: int = 7) -> dict:
    """满意度趋势 — 最近N天每日满意度"""
    start = datetime.now() - timedelta(days=days)

    stmt = select(Interaction).where(
        and_(Interaction.created_at >= start, Interaction.sentiment.isnot(None))
    ).order_by(Interaction.created_at)
    result = await db.execute(stmt)
    interactions = result.scalars().all()

    # 按日期分组
    daily_data = {}
    for item in interactions:
        date_key = item.created_at.strftime("%m-%d")
        if date_key not in daily_data:
            daily_data[date_key] = {"total": 0, "positive": 0}
        daily_data[date_key]["total"] += 1
        if item.sentiment == "positive":
            daily_data[date_key]["positive"] += 1

    dates = []
    scores = []
    counts = []
    for d in sorted(daily_data.keys()):
        dates.append(d)
        data = daily_data[d]
        scores.append(round(data["positive"] / data["total"] * 100, 1) if data["total"] else 0)
        counts.append(data["total"])

    return {
        "dates": dates,
        "satisfaction_scores": scores,
        "interaction_counts": counts,
    }


async def get_hourly_traffic(db: AsyncSession) -> dict:
    """今日各时段人流量分布"""
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    stmt = select(Interaction).where(Interaction.created_at >= today_start)
    result = await db.execute(stmt)
    interactions = result.scalars().all()

    hour_counts = {}
    for h in range(8, 22):  # 景区营业时间 8:00-22:00
        hour_counts[f"{h:02d}:00"] = 0

    for item in interactions:
        hour_key = item.created_at.strftime("%H:00")
        if hour_key in hour_counts:
            hour_counts[hour_key] += 1

    return {
        "hours": list(hour_counts.keys()),
        "counts": list(hour_counts.values()),
    }


async def get_service_summary(db: AsyncSession) -> dict:
    """服务总结：累计服务了多少游客、回答了多少问题"""
    # 累计总数
    total_stmt = select(func.count(Interaction.id))
    result = await db.execute(total_stmt)
    total_interactions = result.scalar() or 0

    # 累计游客数（去重session_id）
    visitor_stmt = select(func.count(func.distinct(Interaction.session_id)))
    result = await db.execute(visitor_stmt)
    total_visitors = result.scalar() or 0

    # 今日数据
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_stmt = select(func.count(Interaction.id)).where(Interaction.created_at >= today_start)
    result = await db.execute(today_stmt)
    today_interactions = result.scalar() or 0

    # 本周数据
    week_start = now - timedelta(days=7)
    week_stmt = select(func.count(Interaction.id)).where(Interaction.created_at >= week_start)
    result = await db.execute(week_stmt)
    week_interactions = result.scalar() or 0

    # 积极率
    positive_stmt = select(func.count(Interaction.id)).where(
        and_(Interaction.sentiment == "positive", Interaction.created_at >= today_start)
    )
    result = await db.execute(positive_stmt)
    today_positive = result.scalar() or 0
    positive_ratio = round(today_positive / today_interactions * 100, 1) if today_interactions else 100.0

    return {
        "total_visitors": total_visitors,
        "total_interactions": total_interactions,
        "today_visitors": 0,  # 由 get_overview 提供精确值
        "today_interactions": today_interactions,
        "week_interactions": week_interactions,
        "positive_ratio": positive_ratio,
        "summary_text": f"AI导游已累计服务 {total_visitors} 位游客，回答了 {total_interactions} 个问题。今日已回答 {today_interactions} 个问题，满意度 {positive_ratio}%。"
    }


async def get_popular_questions(db: AsyncSession, limit: int = 10) -> dict:
    """热门问答 TOP N"""
    stmt = select(FAQStats).order_by(FAQStats.count.desc()).limit(limit)
    result = await db.execute(stmt)
    faqs = result.scalars().all()

    return {
        "questions": [
            {"question": f.question, "count": f.count, "category": f.category or "未分类"}
            for f in faqs
        ]
    }
