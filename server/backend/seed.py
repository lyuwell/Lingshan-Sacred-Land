"""
种子数据脚本 — 比赛演示前运行一次即可
填充景点、知识库、广播、热门问题、数字人配置

使用: python seed.py
"""
import asyncio
import json
from sqlalchemy import select
from database import init_db, async_session
from models import ScenicSpot, KnowledgeDoc, Broadcast, FAQStats, DigitalHumanConfig

# ── 灵山胜境 13 个核心景点 ────────────────
SCENIC_SPOTS = [
    {
        "name": "灵山大佛", "category": "历史遗迹",
        "tags": ["佛教", "青铜", "标志性", "88米"],
        "description": "灵山大佛高88米，是中国最高的青铜立佛，位于祥符禅寺后。大佛面朝太湖，背靠灵山，右手持无畏印，左手持与愿印，寓意庇佑众生平安。登218级台阶可达佛座俯瞰全景区，佛体内部有展览馆，陈列佛教文物和建佛历程。",
        "recommended_duration": 60, "difficulty": "medium", "route_order": 1,
    },
    {
        "name": "灵山梵宫", "category": "文化体验",
        "tags": ["建筑", "艺术", "华藏世界", "殿堂"],
        "description": "灵山梵宫是灵山胜境的核心建筑之一，以华藏世界为主题，气势恢宏。宫殿内部装饰金碧辉煌，精雕细琢，融合了中国传统木雕、彩绘、琉璃等工艺，被称为'东方卢浮宫'。宫内定期上演《灵山吉祥颂》大型演出，展现释迦牟尼成道故事。",
        "recommended_duration": 90, "difficulty": "easy", "route_order": 2,
    },
    {
        "name": "九龙灌浴", "category": "文化体验",
        "tags": ["音乐喷泉", "动态雕塑", "表演", "太子佛"],
        "description": "九龙灌浴是国内最大的动态音乐喷泉群，再现释迦牟尼诞生时'九龙灌浴、沐浴太子'的佛经典故。九条金龙环绕四周，随着音乐向中心太子佛像喷水沐浴，每天定时表演，场面壮观宏大。太子佛一手指天一手指地，寓意'天上天下，唯我独尊'。",
        "recommended_duration": 40, "difficulty": "easy", "route_order": 3,
    },
    {
        "name": "五印坛城", "category": "文化体验",
        "tags": ["藏传佛教", "密宗", "藏式建筑", "坛城"],
        "description": "五印坛城是一座藏式风格的佛教建筑，展示了藏传佛教密宗文化。坛城内部供奉藏传佛像、唐卡和法器，游客可体验转经筒、点酥油灯等藏传佛教仪式。建筑风格融合了西藏布达拉宫和汉式建筑元素，色彩鲜艳，极具视觉冲击力。",
        "recommended_duration": 50, "difficulty": "easy", "route_order": 4,
    },
    {
        "name": "祥符禅寺", "category": "历史遗迹",
        "tags": ["古寺", "禅宗", "钟声", "祈福"],
        "description": "祥符禅寺始建于唐代，是灵山历史最悠久的佛教寺庙。寺内有千年古树和'天下第一钟'——祥符禅钟，重达108吨，每年除夕敲响108声寓意消除烦恼。寺庙保留唐代建筑风格，古朴庄严，是静心礼佛的理想之所。",
        "recommended_duration": 40, "difficulty": "easy", "route_order": 5,
    },
    {
        "name": "天下第一掌", "category": "文化体验",
        "tags": ["佛祖", "拈花", "打卡", "祈福"],
        "description": "天下第一掌是灵山标志性景点之一，是一个巨大的铜雕手掌，呈佛祖拈花造型，掌心刻有法轮图案。游客可登掌拍照，寓意'与佛结缘、掌中乾坤'。掌下有步道可环绕参观，正对太湖，视野开阔。",
        "recommended_duration": 20, "difficulty": "easy", "route_order": 6,
    },
    {
        "name": "三圣殿", "category": "历史遗迹",
        "tags": ["西方三圣", "礼佛", "古建筑"],
        "description": "三圣殿供奉西方三圣——阿弥陀佛、观世音菩萨、大势至菩萨。殿宇古朴庄重，佛像庄严慈悲，是灵山重要的礼佛场所。殿内壁画描绘西方极乐世界景象，色彩绚丽，艺术价值极高。",
        "recommended_duration": 30, "difficulty": "easy", "route_order": 7,
    },
    {
        "name": "曼飞龙塔", "category": "历史遗迹",
        "tags": ["唐风", "宝塔", "古建筑", "观景"],
        "description": "曼飞龙塔是一座仿唐风格的多层宝塔，塔身青砖灰瓦，造型古朴典雅，矗立在湖畔高地之上。登塔可远眺太湖美景和灵山全景，是摄影爱好者的绝佳取景地。塔内设有佛教文化展览，介绍佛塔的演变历史。",
        "recommended_duration": 30, "difficulty": "medium", "route_order": 8,
    },
    {
        "name": "七里堤", "category": "自然风光",
        "tags": ["湖畔", "漫步", "太湖", "休闲"],
        "description": "七里堤是灵山沿太湖修建的湖畔步道，全长约七里（3.5公里），沿途风景秀丽。堤上建有观景亭台和休憩长椅，春夏之际湖风拂面、荷花盛开，是感受江南水乡韵味的绝佳去处。黄昏时分可观赏太湖落日，美不胜收。",
        "recommended_duration": 60, "difficulty": "easy", "route_order": 9,
    },
    {
        "name": "灵山大照壁", "category": "文化体验",
        "tags": ["铜雕", "壁画", "佛教故事", "艺术"],
        "description": "灵山大照壁是中国最大的铜雕壁画群，全长约200米，用铜雕工艺展现了佛教经典故事和灵山建园历程。照壁分为多个主题板块，包括释迦牟尼生平、禅宗祖师传法、江南佛教发展史等，兼具艺术价值和教育意义。",
        "recommended_duration": 30, "difficulty": "easy", "route_order": 10,
    },
    {
        "name": "灵山吉祥颂", "category": "文化体验",
        "tags": ["光影秀", "表演", "佛教故事", "震撼"],
        "description": "《灵山吉祥颂》是灵山梵宫内的大型动态音乐群雕表演，以声光电技术讲述释迦牟尼从诞生到成道的完整故事。演出时长约20分钟，360度环形舞台配合巨型LED屏幕，营造身临其境的观影体验。每天定时多场演出。",
        "recommended_duration": 30, "difficulty": "easy", "route_order": 11,
    },
    {
        "name": "灵山飞瀑", "category": "自然风光",
        "tags": ["瀑布", "山水", "源头", "禅意"],
        "description": "灵山飞瀑是九龙灌浴的水源源头，从山间倾泻而下形成多层瀑布景观。瀑布周边植被茂密，野花遍坡，空气清新。水声潺潺中透着禅意，许多游客在此静坐冥想，感受山水之间的宁静力量。",
        "recommended_duration": 20, "difficulty": "easy", "route_order": 12,
    },
    {
        "name": "入口/游客中心", "category": "休闲娱乐",
        "tags": ["服务", "票务", "咨询", "入口"],
        "description": "游客中心位于灵山胜境主入口，提供票务服务、导览图领取、行李寄存、轮椅租借等服务。中心内有灵山景区全景沙盘模型和数字导览大屏，建议游客入园前先到此了解景区全貌和当日演出时刻表。",
        "recommended_duration": 15, "difficulty": "easy", "route_order": 0,
    },
]

# ── 知识库：讲解词 + 文史资料 + 常见问答 ──
KNOWLEDGE_DOCS = [
    {
        "title": "灵山大佛建造历程",
        "category": "文史资料",
        "content": """灵山大佛于1994年开始筹建，1997年落成开光。大佛高88米，其中佛身79米，莲花座9米，总用铜量约700吨。

建造过程分为三个阶段：
第一阶段（1994-1995）：选址与基础施工。选址于无锡马山秦履峰南麓，面朝太湖，背靠灵山。
第二阶段（1995-1996）：青铜铸造。大佛采用分块铸造后拼装的方式，共铸造了2000多块青铜壁板，由南京晨光机器厂承制。
第三阶段（1996-1997）：组装与开光。1997年11月15日，由中国佛教协会会长赵朴初主持开光典礼，海内外高僧大德共同见证。

大佛的设计参考了洛阳龙门石窟的卢舍那大佛和香港天坛大佛，右手施无畏印（施与众生无畏），左手施与愿印（满足众生愿望），代表了佛陀的慈悲与智慧。""",
        "tags": ["大佛", "历史", "建造"],
        "source": "灵山胜境官方资料",
    },
    {
        "title": "灵山胜境导览讲解词（标准版）",
        "category": "讲解词",
        "content": """各位游客，欢迎来到灵山胜境！灵山胜境位于江苏省无锡市太湖之滨，是国家AAAAA级旅游景区，也是中国著名的佛教文化主题园区。

灵山因唐代高僧玄奘法师途径此地而得名。相传玄奘西天取经归来后曾在此讲经说法，见此地山形如佛祖灵鹫山，故取名"灵山"。

景区内主要景点包括：灵山大佛、灵山梵宫、九龙灌浴、五印坛城、祥符禅寺、天下第一掌、三圣殿、曼飞龙塔、七里堤、灵山大照壁等。

建议游览路线：入口→大照壁→九龙灌浴→天下第一掌→祥符禅寺→灵山大佛→梵宫（含吉祥颂演出）→五印坛城→曼飞龙塔→七里堤。全程约需4-6小时。

景区开放时间：夏季 8:00-17:30，冬季 8:30-17:00。
门票价格：成人票210元，学生/老人半价105元。""",
        "tags": ["导览", "概述", "路线"],
        "source": "景区官方讲解词",
    },
    {
        "title": "佛教基础知识：释迦牟尼生平",
        "category": "文史资料",
        "content": """释迦牟尼（约公元前563年-公元前483年），原名乔达摩·悉达多，是佛教创始人。

生平大事记：
1. 诞生：出生于古印度迦毗罗卫国（今尼泊尔境内），父亲为净饭王。佛经记载太子出生时一手指天一手指地，宣称"天上天下，唯我独尊"，九龙吐水为其沐浴——此即九龙灌浴的佛经来源。
2. 出家：29岁时为寻求解脱人生苦痛之道，深夜离开王宫出家修行。
3. 苦行：在尼连禅河畔苦修6年，日食一麻一麦，形销骨立，最终认识到苦行非解脱之道。
4. 成道：35岁时在菩提伽耶的菩提树下端坐冥想，战胜魔王波旬的诱惑，夜睹明星而悟道成佛。
5. 说法：成道后在鹿野苑初转法轮，度化五比丘，此后45年游化恒河两岸，度化无数众生。
6. 涅槃：80岁时在拘尸那罗城外的娑罗双树下入灭。

核心教义：四圣谛（苦、集、灭、道）、八正道、缘起性空。""",
        "tags": ["佛教", "释迦牟尼", "生平"],
        "source": "佛教基础知识汇编",
    },
    {
        "title": "梵宫建筑艺术赏析",
        "category": "文史资料",
        "content": """灵山梵宫建筑面积约7万平方米，是中国当代佛教建筑的巅峰之作。

建筑风格：融合中国传统宫殿建筑与印度佛教建筑元素，外观采用汉唐风格，内部装饰极尽奢华。

艺术亮点：
- 东阳木雕：宫内大量使用东阳木雕工艺，雕刻面积超过1万平方米，被誉为"中国木雕艺术博物馆"。
- 琉璃壁画：主厅华藏世界巨型琉璃壁画，使用数十万片彩色琉璃拼接而成，描绘华严海会的壮丽景象。
- 穹顶彩绘：梵宫中央穹顶直径30米，绘有曼荼罗图案，色彩绚丽，代表佛教宇宙观。
- 飞天浮雕：墙壁雕刻2000余个飞天形象，姿态各异，栩栩如生。

实用信息：梵宫免费开放（含在景区门票内），内部禁止使用闪光灯拍照。《灵山吉祥颂》演出在梵宫圣坛举行。""",
        "tags": ["梵宫", "建筑", "艺术"],
        "source": "灵山胜境艺术导览",
    },
    {
        "title": "常见问答：交通与门票",
        "category": "常见问答",
        "content": """Q: 灵山胜境怎么去？
A: 地址：江苏省无锡市滨湖区马山镇灵山路1号。自驾导航"灵山胜境"，市区出发约40分钟。公交可乘坐88路、89路至灵山胜境站。无锡站/无锡东站均有旅游专线大巴直达。

Q: 门票多少钱？
A: 成人票210元/人，学生票105元/人（需学生证），60岁以上老人105元/人，1.4米以下儿童免票。门票含梵宫和吉祥颂演出。

Q: 景区开放时间？
A: 夏季（4月-10月）8:00-17:30，冬季（11月-次年3月）8:30-17:00。九龙灌浴每天表演4场：10:00、11:30、14:00、15:30。

Q: 游览需要多长时间？
A: 建议安排4-6小时。如参加梵宫吉祥颂演出 + 登大佛座，建议预留全天。

Q: 景区有餐饮吗？
A: 有。梵宫内有素斋馆（推荐体验），游客中心附近有餐饮街。也可自带食品。

Q: 可以带宠物吗？
A: 不可以。景区禁止携带宠物入内，但游客中心提供宠物暂存服务。""",
        "tags": ["交通", "门票", "FAQ"],
        "source": "游客常见问答汇总",
    },
    {
        "title": "灵山素食文化介绍",
        "category": "讲解词",
        "content": """灵山素斋是灵山胜境的一大特色，传承了千年佛教素食文化。

灵山素斋特点：
1. 食材：以豆制品、菌菇、时令蔬菜为主，讲究原汁原味。
2. 工艺：采用传统素菜烹饪技法，通过刀工和调味呈现出"仿荤"效果，但不用任何动物原料。
3. 名菜：素烤鸭、素东坡肉、灵山罗汉斋、翡翠白玉羹等。

推荐体验：梵宫素斋馆（人均50-80元），环境优雅，可俯瞰太湖。九龙灌浴附近有素食小吃街，提供素面、素包子等快餐。

佛教素食分为三种：
- 全素（斋食）：完全不用动物产品，不食五荤（葱、蒜、韭、薤、兴渠）。
- 蛋奶素：不含肉但可食用蛋奶。
- 方便素（肉边菜）：以素食为主，不严格回避动物成分。

灵山素斋馆为全素标准，请入乡随俗。""",
        "tags": ["素食", "餐饮", "体验"],
        "source": "灵山素食文化手册",
    },
]

# ── 景区广播（底部滚动条） ──
BROADCASTS = [
    {
        "content": "📢 各位游客，九龙灌浴今日演出时间：10:00、11:30、14:00、15:30，请合理安排游览时间。",
        "repeat_count": 3, "speed": 60, "is_active": True,
    },
    {
        "content": "🌸 春季赏花正当时！七里堤沿线樱花、桃花竞相开放，欢迎前往观赏拍照。",
        "repeat_count": 3, "speed": 55, "is_active": True,
    },
    {
        "content": "🙏 灵山梵宫《吉祥颂》大型演出每日上演，请提前30分钟入场，演出期间请保持安静。",
        "repeat_count": 3, "speed": 50, "is_active": True,
    },
    {
        "content": "🌿 温馨提示：请爱护景区环境，不随地吐痰、不乱扔垃圾。景区内禁止吸烟。",
        "repeat_count": 5, "speed": 65, "is_active": True,
    },
    {
        "content": "🕐 灵山大佛佛座将于17:00关闭，登顶需时约20分钟，请合理安排时间。",
        "repeat_count": 3, "speed": 55, "is_active": True,
    },
]

# ── 热门问题（数据大屏展示） ──
FAQ_QUESTIONS = [
    {"question": "灵山大佛有多高？", "normalized_question": "灵山大佛高度", "count": 156, "category": "景点信息"},
    {"question": "门票多少钱？", "normalized_question": "门票价格", "count": 142, "category": "实用信息"},
    {"question": "九龙灌浴什么时候表演？", "normalized_question": "九龙灌浴表演时间", "count": 128, "category": "表演信息"},
    {"question": "怎么去灵山？", "normalized_question": "交通方式", "count": 115, "category": "实用信息"},
    {"question": "灵山梵宫里面有什么？", "normalized_question": "梵宫内容", "count": 98, "category": "景点信息"},
    {"question": "有什么好吃的推荐？", "normalized_question": "餐饮推荐", "count": 87, "category": "餐饮"},
    {"question": "游览需要多长时间？", "normalized_question": "游览时长", "count": 82, "category": "实用信息"},
    {"question": "灵山有什么历史？", "normalized_question": "灵山历史", "count": 76, "category": "历史文化"},
    {"question": "附近有住宿吗？", "normalized_question": "住宿推荐", "count": 65, "category": "实用信息"},
    {"question": "哪些景点必看？", "normalized_question": "必看景点", "count": 58, "category": "路线推荐"},
    {"question": "可以拍照吗？", "normalized_question": "拍照规定", "count": 52, "category": "实用信息"},
    {"question": "五印坛城和梵宫有什么区别？", "normalized_question": "坛城与梵宫区别", "count": 45, "category": "景点信息"},
]


async def seed():
    """写入种子数据（跳过已有数据）"""
    await init_db()

    async with async_session() as db:
        # ── 1. 景点 ──
        existing = (await db.execute(
            select(ScenicSpot)
        )).scalars().all()
        if not existing:
            for s in SCENIC_SPOTS:
                db.add(ScenicSpot(**s))
            print(f"✅ 景点: {len(SCENIC_SPOTS)} 条")

        # ── 2. 知识库 ──
        existing = (await db.execute(
            select(KnowledgeDoc)
        )).scalars().all()
        if not existing:
            for d in KNOWLEDGE_DOCS:
                db.add(KnowledgeDoc(word_count=len(d['content']), **d))
            print(f"✅ 知识库: {len(KNOWLEDGE_DOCS)} 条")

        # ── 3. 广播 ──
        existing = (await db.execute(
            select(Broadcast)
        )).scalars().all()
        if not existing:
            for b in BROADCASTS:
                db.add(Broadcast(**b))
            print(f"✅ 广播: {len(BROADCASTS)} 条")

        # ── 4. 热门问题 ──
        existing = (await db.execute(
            select(FAQStats)
        )).scalars().all()
        if not existing:
            for f in FAQ_QUESTIONS:
                db.add(FAQStats(**f))
            print(f"✅ 热门问题: {len(FAQ_QUESTIONS)} 条")

        # ── 5. 数字人默认配置 ──
        existing = (await db.execute(
            select(DigitalHumanConfig)
        )).scalars().all()
        if not existing:
            db.add(DigitalHumanConfig(
                config_key="appearance",
                config_value={"model": "haruto", "clothing": "default", "skin": "default"}
            ))
            db.add(DigitalHumanConfig(
                config_key="voice",
                config_value={"tts_preset": "young_monk", "speed": 0.78, "pitch": 0}
            ))
            db.add(DigitalHumanConfig(
                config_key="persona",
                config_value={
                    "name": "小景",
                    "greeting": "阿弥陀佛，欢迎来到灵山胜境。我是小景，您的AI导览助手。请问有什么我可以帮您的？",
                    "personality": "热情好客、博学多识、耐心细致",
                    "role": "灵山胜境AI导览员",
                }
            ))
            print("✅ 数字人配置: 3 项")

        await db.commit()
        print("\n🎉 种子数据全部写入完成！")


if __name__ == "__main__":
    asyncio.run(seed())
