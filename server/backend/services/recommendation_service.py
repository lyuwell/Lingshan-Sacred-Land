"""
个性化路线推荐服务
根据游客偏好、游玩时长、体力要求推荐路线
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import ScenicSpot


async def recommend_route(db: AsyncSession, preferences: list[str] = None,
                          duration: int = 120, difficulty: str = "easy") -> dict:
    """
    个性化路线推荐

    Args:
        preferences: 偏好标签，如 ['历史', '美食']
        duration: 计划游玩总时长(分钟)
        difficulty: 体力要求 easy/medium/hard
    """
    preferences = preferences or []

    # 查询所有景点
    result = await db.execute(select(ScenicSpot).order_by(ScenicSpot.route_order))
    all_spots = result.scalars().all()

    if not all_spots:
        return {
            "route_name": "默认路线",
            "spots": [],
            "total_duration": 0,
            "description": "景点数据尚未录入，请先在管理后台添加景点信息。"
        }

    # 评分每个景点
    scored_spots = []
    for spot in all_spots:
        score = 0

        # 偏好匹配
        spot_tags = spot.tags or []
        for pref in preferences:
            if pref in spot_tags:
                score += 10
            if any(pref in tag for tag in spot_tags):
                score += 5

        # 体力匹配
        if difficulty == "hard":
            score += 0  # 都能去
        elif difficulty == "medium":
            if spot.difficulty != "hard":
                score += 5
        else:  # easy
            if spot.difficulty == "easy":
                score += 5

        # 基础分
        score += spot.route_order * 2  # 路线靠前的加分

        scored_spots.append((score, spot))

    # 按评分降序排列
    scored_spots.sort(key=lambda x: x[0], reverse=True)

    # 贪心选择：在时长限制内选评分最高的景点
    selected = []
    total_time = 0
    for score, spot in scored_spots:
        if total_time + spot.recommended_duration <= duration:
            selected.append(spot)
            total_time += spot.recommended_duration

    # 按路线顺序排列
    selected.sort(key=lambda s: s.route_order)

    # 生成路线名称和描述
    if preferences:
        route_name = f"{'·'.join(preferences[:2])}主题路线"
    else:
        route_name = "经典游览路线"

    spot_names = [s.name for s in selected]
    description = f"该路线包含{len(selected)}个景点：{' → '.join(spot_names)}。预计游览{total_time}分钟。"

    return {
        "route_name": route_name,
        "spots": [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "category": s.category,
                "tags": s.tags or [],
                "recommended_duration": s.recommended_duration,
                "difficulty": s.difficulty,
            }
            for s in selected
        ],
        "total_duration": total_time,
        "description": description,
    }
