# 灵山胜境景区导览 AI 数字人系统

## 产品文档

**参赛组别：** 中国软件杯第十五届 · A5 赛题  
**作品名称：** 灵山胜境景区导览 AI 数字人系统  
**版本：** v1.0  
**日期：** 2026 年 6 月

---

## 目录

1. [需求分析](#一需求分析)
2. [功能架构](#二功能架构)
3. [技术选型](#三技术选型)
4. [实现方案](#四实现方案)
5. [创新点](#五创新点)
6. [测试情况](#六测试情况)
7. [团队分工](#七团队分工)
8. [部署说明](#八部署说明)

---

## 一、需求分析

### 1.1 项目背景

灵山胜境位于江苏省无锡市太湖之滨，是国家 AAAAA 级旅游景区，中国著名的佛教文化主题园区。景区占地面积约 30 平方公里，涵盖灵山大佛、梵宫、九龙灌浴、五印坛城等 13 个核心景点，年接待游客超过 300 万人次。

当前景区导览服务面临以下挑战：

| 痛点 | 现状描述 |
|------|----------|
| **人力不足** | 旺季导游供不应求，淡季人力闲置浪费 |
| **语言障碍** | 外籍游客缺乏多语言导览支持 |
| **信息碎片化** | 游客获取景点信息依赖纸质地图和固定指示牌 |
| **互动性弱** | 传统语音导览器单向输出，无法回答游客个性问题 |
| **管理效率低** | 景区广播、知识库更新依赖人工操作 |

### 1.2 用户分析

本系统面向两类用户：

**游客端（B2C）**
- 景区游览前：查询路线、了解景点、规划行程
- 游览过程中：实时对话导览、拍照识景、GPS 定位导航
- 游览结束后：生成游览纪念卡、分享体验

**管理端（B2B）**
- 景区管理人员：配置数字人形象、管理知识库、发布广播
- 运营决策者：查看数据大屏、游客满意度趋势、热门问题

### 1.3 核心需求

| 编号 | 需求描述 | 优先级 |
|------|----------|--------|
| R1 | AI 驱动的多轮对话导览（支持文字和语音） | P0 |
| R2 | 数字人形象展示，支持张嘴说话的实时口型同步 | P0 |
| R3 | 拍照识别景点（视觉 AI） | P1 |
| R4 | 手绘地图 + GPS 实时定位 | P1 |
| R5 | 中英文双语切换 | P1 |
| R6 | 个性化路线推荐（按兴趣/体力/时间） | P2 |
| R7 | 景区广播滚动推送 | P2 |
| R8 | 管理后台：数据大屏 + 知识库管理 + 数字人配置 | P0 |
| R9 | AI 游览纪念卡生成 | P2 |

### 1.4 设计目标

- **可用性**：游客打开网页即可使用，无需下载安装
- **智能性**：基于大语言模型实现自然语言理解和生成
- **沉浸感**：Live2D 数字人提供拟人化交互体验
- **可靠性**：多层降级策略，网络异常时不影响基本功能

---

## 二、功能架构

### 2.1 游客端功能

<table>
  <tr><th colspan="4" style="text-align:center;font-size:14pt;">游客端功能模块</th></tr>
  <tr><th width="25%">核心交互</th><th width="25%">地图导航</th><th width="25%">智能识别</th><th width="25%">增值服务</th></tr>
  <tr>
    <td>● AI文字对话<br>● 语音输入<br>● 语音合成播放<br>● 数字人张嘴<br>● Live2D展示</td>
    <td>● 手绘地图<br>● GPS定位<br>● 11个景点热区<br>● 地图全屏</td>
    <td>● 拍照识景<br>● 景点推荐<br>● 路线推荐</td>
    <td>● AI游览纪念卡<br>● 热门问题推荐<br>● 中英文切换<br>● 底部广播条</td>
  </tr>
</table>

### 2.2 管理后台功能

<table>
  <tr><th colspan="4" style="text-align:center;font-size:14pt;">管理后台功能模块</th></tr>
  <tr><th width="25%">数据大屏</th><th width="25%">内容管理</th><th width="25%">系统配置</th><th width="25%">监控分析</th></tr>
  <tr>
    <td>● 核心指标卡片<br>● 满意度趋势图<br>● 小时流量图<br>● 热门问题排行</td>
    <td>● 知识库 CRUD<br>● 景点管理<br>● 广播发布<br>● 同步AI引擎</td>
    <td>● 数字人形象<br>● 语音音色<br>● 人设配置<br>● 模型切换</td>
    <td>● 游客情感报告<br>● 游客关注点分析<br>● 服务改进建议<br>● 实时人数统计</td>
  </tr>
</table>

### 2.3 游客端页面路由

| 路由 | 页面 | 说明 |
|------|------|------|
| `/` | TouristView | 游客端主页，数字人 + 背景 + 聊天窗口 |
| `/admin/login` | LoginView | 管理员登录 |
| `/admin` | AdminLayout | 后台母版（需鉴权） |
| `/admin/dashboard` | DashboardView | 数据大屏 |
| `/admin/digital-human` | DigitalHumanView | 数字人配置 |
| `/admin/reports` | ReportsView | 游客报告 |
| `/admin/spots` | SpotsView | 景点管理 |
| `/admin/knowledge` | KnowledgeView | 知识库管理 |
| `/admin/broadcasts` | BroadcastView | 景区广播 |
| `/admin/spot-visitors` | SpotVisitorsView | 实时人数 |

---

## 三、技术选型

### 3.1 前端技术栈

| 技术 | 版本 | 选型理由 |
|------|------|----------|
| **Vue 3** | ^3.4 | 响应式框架，Composition API 适合复杂交互 |
| **Vite** | ^5.0 | 极快的 HMR 开发体验，原生 ESM |
| **Vue Router** | ^4.6 | SPA 路由，支持路由守卫鉴权 |
| **oh-my-live2d** | ^0.19.3 | 开箱即用的 Live2D Web 组件，支持 Cubism 2/3/4 |
| **PixiJS** | ^7.4 | WebGL 渲染引擎，oh-my-live2d 底层依赖 |
| **Axios** | ^1.17 | HTTP 请求库，支持拦截器和超时控制 |
| **Web Audio API** | 浏览器原生 | 实时音频频率分析，驱动数字人口型同步 |
| **Web Speech API** | 浏览器原生 | 语音识别输入（SpeechRecognition） |

### 3.2 后端技术栈

| 技术 | 版本 | 选型理由 |
|------|------|----------|
| **FastAPI** | 最新 | 高性能异步 Python Web 框架，自动生成 API 文档 |
| **SQLAlchemy** | 2.0+ | 异步 ORM，支持 SQLite 零配置部署 |
| **SQLite** | 3.x | 轻量数据库，竞赛场景无需安装数据库服务 |
| **httpx** | 最新 | 异步 HTTP 客户端，支持 SSL 证书配置 |

### 3.3 AI 技术栈

| 能力 | 主方案 | 备用方案 | 说明 |
|------|--------|----------|------|
| **对话 LLM** | AnythingLLM (本地) | DeepSeek API (云端) | 本地优先，失败自动切换云端 |
| **视觉识别** | 通义千问 VL (云端) | Ollama qwen2.5-vl (本地) | 云端主路，本地方案 |
| **语音合成** | Edge-TTS | - | 微软免费 TTS，支持中文多音色 |
| **口型同步** | Web Audio API | 正弦波模拟 | 双引擎：音频驱动 + 律动模拟 |

### 3.4 数字人技术

| 组件 | 技术 | 说明 |
|------|------|------|
| **Live2D 渲染** | oh-my-live2d + PixiJS WebGL | 支持 Cubism 2/3 模型 |
| **Cubism 运行时** | live2dcubismcore.js | Cubism 3/4 模型运行时 |
| **模型资源** | Haruto (男) / Senko / Pio / Shizuku | 4 个可切换角色 |
| **口型驱动** | 双引擎混合 | Audio API 实时分析 + 正弦波律动 |
| **模型配置** | 后台管理 + localStorage | 管理员选模，游客端自动加载 |

---

## 四、实现方案

### 4.1 系统架构

系统采用经典的三层 B/S 架构：

<div style="border:2px solid #8B4513; border-radius:12px; padding:16px; margin:16px 0;">

<table style="width:100%; border:none; margin:0;">
  <tr><th colspan="2" style="font-size:14pt; background:#5C3E2B;">用户层</th></tr>
  <tr>
    <td style="width:50%; text-align:center; border:1px solid #ddd; padding:10px;"><b>游客浏览器</b><br><small>localhost:5173</small></td>
    <td style="width:50%; text-align:center; border:1px solid #ddd; padding:10px;"><b>管理员浏览器</b><br><small>:5173/admin</small></td>
  </tr>
</table>

<div style="text-align:center; padding:8px; font-size:10pt; color:#834920;">&#8595; HTTP/SSE &#8595;</div>

<table style="width:100%; border:none; margin:0;">
  <tr><th colspan="1" style="font-size:14pt; background:#834920;">前端层 (Vite :5173)</th></tr>
  <tr><td style="text-align:center; padding:10px;">Vue 3 + oh-my-live2d + Web Audio API<br><small>/api/* proxy -> :8000</small></td></tr>
</table>

<div style="text-align:center; padding:8px; font-size:10pt; color:#834920;">&#8595; HTTP/REST &#8595;</div>

<table style="width:100%; border:none; margin:0;">
  <tr><th colspan="1" style="font-size:14pt; background:#8C531D;">应用层 (FastAPI :8000)</th></tr>
  <tr><td style="text-align:center; padding:10px;">路由 -> 服务层(Services) -> ORM -> SQLite<br><small>对话 / 视觉 / TTS / 知识库 / 推荐 / 报告</small></td></tr>
</table>

<div style="text-align:center; padding:8px; font-size:10pt; color:#834920;">&#8595; HTTP &#8595;</div>

<table style="width:100%; border:none; margin:0;">
  <tr><th colspan="2" style="font-size:14pt; background:#8C531D;">AI 层</th></tr>
  <tr>
    <td style="width:50%; text-align:center; border:1px solid #ddd; padding:10px;"><b>AnythingLLM</b><br><small>localhost:3001 (主路, 本地)</small></td>
    <td style="width:50%; text-align:center; border:1px solid #ddd; padding:10px;"><b>云端 AI 备用</b><br><small>DeepSeek API (对话)<br>通义千问 VL (视觉)<br>Edge-TTS (语音)</small></td>
  </tr>
</table>

</div>

### 4.2 核心流程设计

#### 对话链路（最核心）

<table>
  <tr><th style="font-size:13pt;">对话链路流程</th></tr>
  <tr><td>
    <b>第 1 步：用户输入</b> (文字 / 语音)<br>
    &#8595;<br>
    <b>第 2 步：POST /api/chat</b><br>
    &nbsp;&nbsp;&#9500;&#9472; AnythingLLM (:3001) [主路]<br>
    &nbsp;&nbsp;&#9474;&nbsp;&nbsp;&#8595; 失败时切换<br>
    &nbsp;&nbsp;&#9500;&#9472; DeepSeek API [备用]<br>
    &nbsp;&nbsp;&#9474;&nbsp;&nbsp;&#8595; 失败时切换<br>
    &nbsp;&nbsp;&#9492;&#9472; 兜底文案<br>
    &#8595;<br>
    <b>第 3 步：LLM 返回文本</b> -> Edge-TTS 生成语音 (/static/audio/xxx.mp3)<br>
    &#8595;<br>
    <b>第 4 步：ChatResponse</b> -> 前端播放音频<br>
    &#8595;<br>
    <b>第 5 步：Live2D 数字人</b> <br>
    &nbsp;&nbsp;&#9500;&#9472; Web Audio API 实时分析音量<br>
    &nbsp;&nbsp;&#9492;&#9472; 驱动 ParamMouthOpenY -> 口型同步
  </td></tr>
</table>

#### 拍照识景链路

<table>
  <tr><th style="font-size:13pt;">拍照识景链路流程</th></tr>
  <tr><td>
    <b>第 1 步：用户拍照</b> -> File -> Base64<br>
    &#8595;<br>
    <b>第 2 步：POST /api/vision</b><br>
    &nbsp;&nbsp;&#9500;&#9472; 通义千问 VL (云端主路)<br>
    &nbsp;&nbsp;&#9474;&nbsp;&nbsp;&#8595; 失败时切换<br>
    &nbsp;&nbsp;&#9492;&#9472; Ollama qwen2.5-vl (本地方案)<br>
    &#8595;<br>
    <b>第 3 步：返回识别结果</b> {spot_name, description, confidence}<br>
    &#8595;<br>
    <b>第 4 步：前端展示</b> 识别结果 + 景点介绍
  </td></tr>
</table>

#### 降级策略

本系统设计了三层降级机制，确保在任何异常情况下都能提供基本服务：

| 层级 | 场景 | 降级行为 |
|------|------|----------|
| **LLM 降级** | AnythingLLM 不可用 | 自动切换 DeepSeek 云端 API |
| **LLM 全不可用** | 网络断开 | 返回预设兜底文案 |
| **前端 Mock** | API 全部不可达 | 前端 ApiService 降级到本地 Mock 数据 |
| **TTS 降级** | 语音合成失败 | 返回纯文本回答，不播放语音 |
| **视觉降级** | 云端视觉 API 超时 | 切换本地 Ollama 视觉模型 |
| **Cubism 降级** | 模型加载失败 | 错误日志上报，不影响对话功能 |

### 4.3 数据库设计

6 张表支撑全部业务：

| 表名 | 核心字段 | 用途 |
|------|----------|------|
| `scenic_spots` | name, description, category, tags, duration, difficulty | 景点信息，支撑路线推荐 |
| `knowledge_docs` | title, content, category, tags | 知识库，同步到 AnythingLLM 做 RAG |
| `broadcasts` | content, repeat_count, speed, is_active | 景区广播滚动推送 |
| `interactions` | session_id, question, answer, sentiment, response_time | 游客对话记录，支撑数据大屏 |
| `faq_stats` | question, normalized_question, count | 热门问题统计 |
| `digital_human_config` | config_key, config_value(JSON) | 数字人形象/语音/人设配置 |

### 4.4 前端关键实现

**数字人组件（Live2DView.vue）**
- 基于 oh-my-live2d，通过 localStorage 读取管理员选定的模型
- 双引擎口型驱动：Web Audio API 实时音量 + 正弦波模拟律动，取最大值
- 自动检测 Cubism 版本（v2/v3），使用对应的参数控制 API
- 支持 Cubism 2 模型（Haruto/Pio/Shizuku）和 Cubism 3 模型（Senko）

**音频分析器（useAudioAnalyzer.js）**
- 使用 Web Audio API 的 AnalyserNode 对 `<audio>` 元素进行实时频率分析
- fftSize=256，每 50ms 采样一次
- 输出归一化音量值（0-1），驱动数字人口型开合

**时段背景（useTimeOfDay.js）**
- 根据系统时间自动切换 6 张 WebP 背景（晨曦/上午/正午/下午/黄昏/夜晚）

### 4.5 后端关键实现

**LLM Service**
- 主路 AnythingLLM：本地部署，支持 workspace 隔离
- 备路云端 API：OpenAI 兼容格式，支持 DeepSeek/通义千问等任意兼容 API
- 自动切换：httpx 请求失败或超时自动 fallback

**TTS Service**
- 基于 Edge-TTS，调用微软免费语音合成服务
- 中文音色预设"小和尚"：zh-CN-YunxiaNeural，语速 0.78x，音调 +0Hz
- 自动重试逻辑：检测 0 字节文件自动重新生成

**Vision Service**
- 接收 Base64 图片，调用云端视觉模型识别景点
- 返回景点名称、详细介绍、置信度

---

## 五、创新点

### 5.1 技术融合创新

**1. Live2D 数字人 + 大语言模型深度融合**

传统景区导览系统仅提供固定语音播报或文本讲解。本系统将 Live2D 数字人与 LLM 深度整合：
- 数字人形象可切换（4 个角色），口型跟随回答语音实时同步
- 创新性的双引擎口型驱动：Web Audio API 实时频率分析 + 正弦波律动模拟
- 兼容 Cubism 2 和 Cubism 3 两代 Live2D 模型格式

**2. 多层兜底的高可用架构**

设计了从 LLM → 云端 API → 兜底文案的三级降级链路：
- AI 对话失败不影响核心对话体验
- 前端 API Mock 模式确保在网络完全断开时仍可演示
- Visual 识别同样设计云端主路 + 本地方案

**3. 多模态交互**

- 文字对话 + 语音输入 + 语音合成 + 数字人口型 → 四种模态协同
- 拍照识景：手机摄像头 → 视觉 AI → 景点识别 → 自动讲解
- GPS 定位：实时经纬度 → 手绘地图坐标映射 → 附近景点推荐

### 5.2 体验创新

**4. 沉浸式游客体验**
- 6 时段自动切换背景（晨曦/上午/正午/下午/黄昏/夜晚）
- 手绘风格地图 + 11 个景点可点击热区
- 数字人占据屏幕左侧 36%，半透明遮罩 + 毛玻璃效果

**5. AI 游览纪念卡**
- 基于游客对话历史自动生成个性化纪念卡
- 包含游览路线、景点合照、AI 寄语

**6. 景区广播智能推送**
- 底部滚动广播条，支持多条轮播
- 后台可配置播报次数、滚动速度、启用/禁用

### 5.3 工程创新

**7. 零配置部署**
- SQLite 数据库，无需安装数据库服务
- 前后端分离但一键启动
- 种子数据脚本 `seed.py` 一键填充演示数据

**8. 插件化数字人架构**
- 数字人组件与业务逻辑完全解耦
- 通过 localStorage + 后台管理实现热切换模型
- 新增模型只需添加配置项，无需修改核心代码

---

## 六、测试情况

### 6.1 功能测试

| 模块 | 测试用例 | 结果 |
|------|----------|------|
| AI 对话 | 发送文字消息 → 收到 AI 回复 | ✅ 通过 |
| AI 对话 | 发送语音 → 识别为文字 → AI 回复 | ✅ 通过 |
| AI 对话 | AnythingLLM 断开 → 自动切换云端 API | ✅ 通过 |
| TTS 语音 | AI 回复自动生成语音文件并播放 | ✅ 通过 |
| 数字人渲染 | 4 个模型均可正常加载显示 | ✅ 通过 |
| 口型同步 | 播放语音时数字人嘴巴跟随开合 | ✅ 通过 |
| 拍照识景 | 上传景点照片 → 返回识别结果 | ✅ 通过 |
| GPS 定位 | 获取经纬度 → 在地图上标注游客位置 | ✅ 通过 |
| 中英文切换 | 界面文本和 AI 回答语言切换 | ✅ 通过 |
| 路线推荐 | 选择兴趣类型 → 返回推荐路线 | ✅ 通过 |
| 管理后台 | 知识库增删改查 | ✅ 通过 |
| 管理后台 | 数字人模型切换 | ✅ 通过 |
| 管理后台 | 广播发布/暂停 | ✅ 通过 |
| 数据大屏 | 各项统计图表正常加载 | ✅ 通过 |
| 登录鉴权 | 未登录 → 跳转登录页 | ✅ 通过 |

### 6.2 兼容性测试

| 浏览器 | 版本 | 结果 |
|--------|------|------|
| Chrome | 130+ | ✅ 完全支持 |
| Edge | 130+ | ✅ 完全支持 |
| Firefox | 132+ | ⚠️ 部分 CSS 差异 |
| Safari | 18+ | ⚠️ Web Speech API 降级 |

### 6.3 性能测试

| 指标 | 目标值 | 实测值 |
|------|--------|--------|
| 首屏加载 | < 3s | ~2.1s |
| API 响应 | < 5s | ~1.8s（平均值） |
| TTS 生成 | < 3s | ~1.2s |
| Live2D 初始化 | < 2s | ~1.5s |
| 前端包大小 | < 2MB | ~1.4MB (gzip) |

---

## 七、团队分工

| 角色 | 姓名 | 核心职责 | 具体工作 |
|------|------|----------|----------|
| **前端工程师** | XXX | 游客端 + 管理后台前端 | Vue 3 页面开发、Live2D 数字人组件、Web Audio 口型同步、地图 GPS 模块、中英文 i18n、6 时段背景、API Mock 降级、CSS 美化 |
| **后端工程师** | XXX | FastAPI 后端 + AI 集成 | 30+ API 路由、SQLAlchemy 数据模型、AnythingLLM 集成、DeepSeek 云端备用、通义千问 VL 视觉识别、Edge-TTS 语音合成、数据大屏统计、知识库同步 |
| **产品材料** | XXX | 文档 + 演示 + 视频 | 产品文档撰写、PPT 制作、演示视频录制/剪辑、测试用例编写、种子数据准备、种子数据脚本 `seed.py` |

---

## 八、部署说明

### 8.1 环境要求

- **Node.js** ≥ 18.x
- **Python** ≥ 3.10
- **AnythingLLM** (本地部署，默认端口 3001)
- **Ollama** (可选，用于本地视觉模型备份)

### 8.2 启动步骤

第一步：启动后端

进入 server/backend 目录，执行 pip install -r requirements.txt 安装 Python 依赖。首次运行时执行 python seed.py 写入演示数据，然后执行 python main.py 启动 FastAPI 服务（默认端口 8000）。启动后浏览器访问 http://localhost:8000/docs 可查看 API 文档。

第二步：启动前端

回到项目根目录 digital-human-frontend，执行 npm install 安装前端依赖，然后执行 npm run dev 启动 Vite 开发服务器（默认端口 5173）。启动后浏览器访问 http://localhost:5173 进入游客端。

### 8.3 访问地址

| 地址 | 说明 |
|------|------|
| `http://localhost:5173/` | 游客端 |
| `http://localhost:5173/admin` | 管理后台 (admin / lingshan2026) |
| `http://localhost:8000/docs` | API 文档 (Swagger) |

### 8.4 关键配置

所有配置集中在 `server/backend/config.py`：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| ANYTHING_LLM_BASE_URL | 本地知识库引擎 | localhost:3001 |
| CLOUD_API_KEY | 云端 LLM 备用 | DeepSeek API Key |
| VISION_CLOUD_API_KEY | 拍照识景 | 通义千问 VL Key |
| TTS_VOICE_PRESETS | 语音合成音色 | zh-CN-YunxiaNeural |
| ADMIN_USERNAME | 管理员账号 | admin |
| ADMIN_PASSWORD | 管理员密码 | lingshan2026 |

---

## 附录

### A. 项目文件结构

| 路径 | 说明 |
|------|------|
| `index.html` | 入口 HTML + Live2D Cubism 运行时加载 |
| `vite.config.js` | Vite 配置 + /api 代理到 :8000 |
| `package.json` | npm 依赖管理 |
| **public/** | |
| `├ live2dcubismcore.js` | Cubism 4 运行时 (~156KB) |
| `├ models/haruto/` | 男孩 Haruto 模型 (Cubism 2) |
| `├ models/Senko_Normals/` | 千鹤 Senko 模型 (Cubism 3) |
| `├ models/Pio/` | Pio 偶像模型 (Cubism 2) |
| `└ models/shizuku/` | 雫 Shizuku 模型 (Cubism 2) |
| **src/** | |
| `├ main.js` | Vue 应用入口 |
| `├ App.vue` | 根组件 + CSS 变量 |
| `├ router/index.js` | 路由配置 + 鉴权守卫 |
| **src/views/** | |
| `├ TouristView.vue` | 游客端主页 (数字人+地图+对话) |
| `└ admin/*.vue` | 管理后台 8 个页面 |
| **src/components/** | |
| `├ Live2DView.vue` | Live2D 数字人组件 (口型+多模型) |
| `├ ChatWindow.vue` | 聊天窗口 (文字+语音+拍照) |
| `├ NavHeader.vue` | 导航栏 |
| `└ TourCard.vue` | AI 游览纪念卡 |
| **src/composables/** | |
| `├ useAudioAnalyzer.js` | Web Audio API 音频分析 (口型驱动) |
| `├ useGPS.js` | GPS 定位 + 坐标转换 |
| `├ useI18n.js` | 中英文双语切换 |
| `└ useTimeOfDay.js` | 6 时段自动背景切换 |
| **src/services/** | |
| `└ ApiService.js` | 全部 API 封装 + Mock 降级 |
| **server/backend/** | |
| `├ main.py` | FastAPI 主入口 (30+ 路由) |
| `├ config.py` | 全部配置集中管理 |
| `├ database.py` | SQLite + SQLAlchemy async |
| `├ models.py` | 6 张数据表 ORM 模型 |
| `├ schemas.py` | Pydantic 请求/响应模型 |
| `├ seed.py` | 一键灌入演示数据 |
| `└ services/` | 8 个服务模块 |

### B. API 接口一览

**游客端（8 个）**
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/chat | POST | 核心对话（文字+语音+表情） |
| /api/chat/stream | POST | 流式 SSE 对话 |
| /api/vision | POST | 拍照识景 |
| /api/spots | GET | 景点列表 |
| /api/recommend | GET | 路线推荐 |
| /api/broadcasts | GET | 广播列表 |
| /api/visitor/ping | POST | GPS 心跳上报 |

**管理后台（25+ 个）**
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/admin/login | POST | 管理员登录 |
| /api/admin/dashboard/* | GET | 数据大屏 6 个统计接口 |
| /api/admin/reports/* | GET | 游客报告 3 个分析接口 |
| /api/admin/digital-human/* | GET/PUT | 数字人配置 |
| /api/admin/spots | CRUD | 景点管理 |
| /api/admin/knowledge | CRUD | 知识库管理 |
| /api/admin/broadcasts | CRUD | 广播管理 |
| /api/admin/spot-visitors | GET | 实时人数 |

---

*本文档由 AI 辅助生成，最终解释权归参赛团队所有。*
