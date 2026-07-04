import { ref } from 'vue'

// 共享语言状态（游客端+管理端共用）
const lang = ref('zh')

const zh = {
  nav: {
    qa: '景点问答', photo: '拍照识景', recommend: '路线推荐',
    hot: '热门问题', language: '切换语言', notice: '🔔'
  },
  home: {
    mapToggle: '点击展开3D地图', guideName: '小弥随身导览',
    statusPlaying: '🔊 正在播报中...', statusListening: '🎙️ 正在倾听中...', statusIdle: ''
  },
  map: {
    guideName: '小弥随身导览', backBtn: '⬅️ 返回主页', gpsTitle: '罗盘寻踪 (真实GPS)',
    statusPlaying: '🔊 正在讲解景点...', gpsLocating: '正在寻踪定位施主所在位置，请稍候...',
    gpsError: '未能获取GPS，查看下方导览定位信息', gpsNoPerm: '❌ 未开启浏览器定位权限',
    gpsScanning: '📡 正在拦截卫星信号...', refreshBtn: '刷新真实位置', retrying: '重试中...',
    gpsSuccess: '施主，感应到您当前位于【{spot}】附近。',
  },
  chat: {
    placeholder: '请输入您想了解的内容...', voiceInput: '（语音转换）：大佛在哪里？',
    hotQuestion: '大家最近都在问什么问题？', hotAnswer: '🔥 大家最近都在问以下热门问题：',
  },
  spots: { fanGong: '梵宫', daFo: '灵山大佛', jiuLong: '九龙灌浴', default: '灵山胜境风景区', entrance: '景区大门' },
  // 管理后台
  admin: {
    logo: '🧘 灵山后台',
    backToSite: '⬅ 返回游客端',
    logout: '退出登录',
    langSwitch: '🌐 English',
    // 菜单
    menu: {
      dashboard: '📊 数据大屏',
      digitalHuman: '🧘 数字人形象',
      reports: '📋 游客报告',
      spots: '🏔️ 景点管理',
      knowledge: '📚 知识库',
      broadcasts: '📢 景区广播',
      spotVisitors: '👥 景点实时人数',
    },
    // 登录
    login: {
      title: '灵山胜境 · 管理后台',
      username: '用户名',
      password: '密码',
      login: '登 录',
      logging: '登录中...',
      error: '用户名或密码错误',
      backHome: '⬅ 返回游客端',
    },
    // 数据大屏
    dashboard: {
      todayVisitors: '今日服务人次',
      weekInteractions: '本周交互次数',
      avgResponse: '平均响应时间',
      satisfaction: '满意度',
      trendTitle: '📈 满意度趋势（近7天）',
      hourlyTitle: '⏰ 今日各时段流量',
      popularTitle: '🔥 热门问答 TOP 10',
      noData: '暂无数据',
      noTrend: '暂无趋势数据',
      noTraffic: '暂无流量数据',
    },
    // 数字人形象
    digitalHuman: {
      appearance: '🧘 外观设置',
      model: '模型',
      clothing: '服装',
      voice: '🔊 声音设置',
      voicePreset: '音色预设',
      speed: '语速',
      pitch: '音调',
      persona: '💬 人设配置',
      name: '名称',
      greeting: '欢迎语',
      personality: '性格',
      save: '💾 保存配置',
      saving: '保存中...',
      saveOk: '✅ 保存成功',
      saveFail: '❌ 保存失败',
    },
    // 游客报告
    reports: {
      sentiment: '😊 情感趋势',
      attention: '🔍 关注点分析',
      suggestions: '💡 服务建议',
      sentimentTitle: '情感分布',
      totalInteractions: '总交互次数',
      positive: '积极',
      neutral: '中性',
      negative: '消极',
      topCategories: 'Top 关注类别',
      topQuestions: 'Top 热门问题',
      priority: '优先级',
      noSuggestions: '暂无服务建议',
    },
    // 景点管理
    spots: {
      addTitle: '➕ 添加景点',
      name: '景点名称',
      category: '分类',
      duration: '建议时长(分钟)',
      difficulty: '难度',
      tags: '标签，逗号分隔',
      description: '景点描述',
      add: '添加景点',
      adding: '添加中...',
      addOk: '✅ 添加成功',
      addFail: '❌ 失败',
      listTitle: '🏔️ 景点列表',
      empty: '暂无景点，请添加',
      del: '删除',
      confirmDel: '确认删除？',
      easy: '轻松', medium: '中等', hard: '挑战',
    },
    // 知识库
    knowledge: {
      totalDocs: '共 {n} 篇文档',
      totalWords: '总计 {n} 字',
      search: '🔍 搜索标题/内容...',
      allCategory: '全部分类',
      newDoc: '➕ 新建文档',
      anythingllm: '🧠 AnythingLLM',
      edit: '✏️ 编辑',
      sync: '🔄 同步到AI',
      syncing: '同步中...',
      del: '🗑 删除',
      empty: '暂无文档',
      editTitle: '编辑文档',
      newTitle: '新建文档',
      title: '文档标题',
      content: '文档内容',
      source: '来源（可选）',
      save: '💾 保存',
      saving: '保存中...',
      cancel: '取消',
      saveOk: '✅ 保存成功',
      saveFail: '❌ 保存失败',
      synced: '✅ 已同步',
      notSynced: '⚠ 未同步',
      confirmDel: '确认删除？',
    },
    // 广播
    broadcast: {
      placeholder: '输入广播内容...',
      speed: '滚动速度',
      fast: '高速', quicker: '较快', normal: '正常', slow: '较慢', slower: '慢速',
      times: '播 {n} 遍',
      publish: '📢 发布',
      pause: '⏸ 暂停',
      resume: '▶ 启用',
      del: '删除',
      paused: '已暂停',
      empty: '暂无广播',
      confirmDel: '确认删除？',
    },
    // 景点实时人数
    spotVisitors: {
      title: '📍 各景点实时人数',
      hint: '每 5 秒自动刷新 · 基于GPS心跳',
      total: '景区总人数预估',
      unit: '人',
    },
  },
}

const en = {
  nav: {
    qa: 'Guide Q&A', photo: 'Visual Guide', recommend: 'Routes',
    hot: 'Trending', language: 'Language', notice: '🔔'
  },
  home: {
    mapToggle: 'Click to Open 3D Map', guideName: 'Xiao Mi Guide',
    statusPlaying: '🔊 Broadcasting...', statusListening: '🎙️ Listening...', statusIdle: ''
  },
  map: {
    guideName: 'Xiao Mi Guide', backBtn: '⬅️ Back Home', gpsTitle: 'Real-time GPS',
    statusPlaying: '🔊 Narrating...', gpsLocating: 'Locating your position...',
    gpsError: 'GPS signal weak.', gpsNoPerm: '❌ GPS permission denied',
    gpsScanning: '📡 Scanning satellite signal...', refreshBtn: 'Refresh Position',
    retrying: 'Retrying...', gpsSuccess: 'Welcome to Lingshan!',
  },
  chat: {
    placeholder: 'Please enter here...', voiceInput: '(Voice): Where is the Big Buddha?',
    hotQuestion: 'What are the trending questions?', hotAnswer: '🔥 Top Trending Questions:',
  },
  spots: { fanGong: 'Brahma Palace', daFo: 'Lingshan Giant Buddha', jiuLong: 'Nine Dragons Bath', default: 'Lingshan Scenic Area', entrance: 'Scenic Entrance' },
  // Admin
  admin: {
    logo: '🧘 Lingshan Admin',
    backToSite: '⬅ Back to Site',
    logout: 'Logout',
    langSwitch: '🌐 中文',
    menu: {
      dashboard: '📊 Dashboard',
      digitalHuman: '🧘 Digital Human',
      reports: '📋 Reports',
      spots: '🏔️ Spots',
      knowledge: '📚 Knowledge Base',
      broadcasts: '📢 Broadcasts',
      spotVisitors: '👥 Real-time Visitors',
    },
    login: {
      title: 'Lingshan · Admin Panel',
      username: 'Username',
      password: 'Password',
      login: 'Login',
      logging: 'Logging in...',
      error: 'Invalid username or password',
      backHome: '⬅ Back to Site',
    },
    dashboard: {
      todayVisitors: 'Today Visitors',
      weekInteractions: 'Weekly Interactions',
      avgResponse: 'Avg Response Time',
      satisfaction: 'Satisfaction',
      trendTitle: '📈 Satisfaction Trend (7 days)',
      hourlyTitle: '⏰ Hourly Traffic Today',
      popularTitle: '🔥 Top 10 Questions',
      noData: 'No data',
      noTrend: 'No trend data',
      noTraffic: 'No traffic data',
    },
    digitalHuman: {
      appearance: '🧘 Appearance',
      model: 'Model',
      clothing: 'Clothing',
      voice: '🔊 Voice Settings',
      voicePreset: 'Voice Preset',
      speed: 'Speed',
      pitch: 'Pitch',
      persona: '💬 Persona',
      name: 'Name',
      greeting: 'Greeting',
      personality: 'Personality',
      save: '💾 Save Config',
      saving: 'Saving...',
      saveOk: '✅ Saved',
      saveFail: '❌ Save Failed',
    },
    reports: {
      sentiment: '😊 Sentiment',
      attention: '🔍 Attention',
      suggestions: '💡 Suggestions',
      sentimentTitle: 'Sentiment Distribution',
      totalInteractions: 'Total Interactions',
      positive: 'Positive',
      neutral: 'Neutral',
      negative: 'Negative',
      topCategories: 'Top Categories',
      topQuestions: 'Top Questions',
      priority: 'Priority',
      noSuggestions: 'No suggestions',
    },
    spots: {
      addTitle: '➕ Add Spot',
      name: 'Spot Name',
      category: 'Category',
      duration: 'Duration (min)',
      difficulty: 'Difficulty',
      tags: 'Tags, comma separated',
      description: 'Description',
      add: 'Add Spot',
      adding: 'Adding...',
      addOk: '✅ Added',
      addFail: '❌ Failed',
      listTitle: '🏔️ Spot List',
      empty: 'No spots yet',
      del: 'Delete',
      confirmDel: 'Confirm delete?',
      easy: 'Easy', medium: 'Medium', hard: 'Hard',
    },
    knowledge: {
      totalDocs: '{n} docs',
      totalWords: '{n} words total',
      search: '🔍 Search title/content...',
      allCategory: 'All Categories',
      newDoc: '➕ New Doc',
      anythingllm: '🧠 AnythingLLM',
      edit: '✏️ Edit',
      sync: '🔄 Sync to AI',
      syncing: 'Syncing...',
      del: '🗑 Delete',
      empty: 'No documents',
      editTitle: 'Edit Document',
      newTitle: 'New Document',
      title: 'Title',
      content: 'Content',
      source: 'Source (optional)',
      save: '💾 Save',
      saving: 'Saving...',
      cancel: 'Cancel',
      saveOk: '✅ Saved',
      saveFail: '❌ Save Failed',
      synced: '✅ Synced',
      notSynced: '⚠ Not Synced',
      confirmDel: 'Confirm delete?',
    },
    broadcast: {
      placeholder: 'Enter broadcast content...',
      speed: 'Speed',
      fast: 'Fast', quicker: 'Quicker', normal: 'Normal', slow: 'Slow', slower: 'Slower',
      times: '{n} times',
      publish: '📢 Publish',
      pause: '⏸ Pause',
      resume: '▶ Resume',
      del: 'Delete',
      paused: 'Paused',
      empty: 'No broadcasts',
      confirmDel: 'Confirm delete?',
    },
    spotVisitors: {
      title: '📍 Real-time Visitors by Spot',
      hint: 'Auto refresh every 5s · GPS based',
      total: 'Estimated Total Visitors',
      unit: 'people',
    },
  },
}

const dict = { zh, en }

export function useI18n() {
  function t(key) {
    const keys = key.split('.')
    let result = dict[lang.value]
    for (const k of keys) {
      result = result?.[k]
    }
    return result ?? key
  }

  function setLang(l) { lang.value = l }

  function getNavItems() {
    return [
      { id: 'qa', name: t('nav.qa'), iconLeft: '🧘', iconRight: '🧭' },
      { id: 'photo', name: t('nav.photo'), iconLeft: '🌸', iconRight: '🧭' },
      { id: 'recommend', name: t('nav.recommend'), iconLeft: '🧭', iconRight: '🧭' },
      { id: 'hot', name: t('nav.hot'), iconLeft: '🔥', iconRight: '🧭' },
      { id: 'language', name: t('nav.language'), iconLeft: '🌐', iconRight: '🧭' },
    ]
  }

  return { lang, t, setLang, getNavItems }
}
