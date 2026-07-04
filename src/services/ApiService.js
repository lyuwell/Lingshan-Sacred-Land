import axios from 'axios'

const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

// 自动附加 admin token
http.interceptors.request.use(config => {
  const token = localStorage.getItem('admin_token')
  if (token && config.url.startsWith('/admin')) {
    config.headers['x-admin-token'] = token
  }
  return config
})

// 401 自动跳转登录页（不删除 token，只在当前页面 session 标记过期）
http.interceptors.response.use(
  res => res,
  err => {
    if (err.response?.status === 401) {
      const path = window.location.pathname
      // 只在管理页面触发，避免游客端被误踢
      if (path.startsWith('/admin') && !path.includes('/login')) {
        localStorage.removeItem('admin_token')
        window.location.replace('/admin/login')
      }
    }
    return Promise.reject(err)
  }
)

// ---- 开发模式 Mock 回退 ----
const USE_MOCK = false // 改为 true 可在后端不可用时用 mock

const mock = {
  chat: {
    text: '灵山大佛位于景区中部，祥符禅寺旁，高88米，是中国最高的青铜立佛。',
    emotion: '微笑',
    audio_url: 'https://www.w3school.com.cn/i/horse.mp3',
    session_id: 'mock_session',
    language: 'zh',
  },
  vision: {
    spot_name: '灵山大佛',
    description: '这是灵山大佛，高88米...',
    confidence: '高',
  },
  spots: [
    { id: 1, name: '灵山大佛', description: '...', category: '佛像', tags: ['佛教'], recommended_duration: 60, difficulty: 'easy' },
    { id: 2, name: '梵宫', description: '...', category: '建筑', tags: ['艺术'], recommended_duration: 90, difficulty: 'easy' },
    { id: 3, name: '九龙灌浴', description: '...', category: '表演', tags: ['喷泉'], recommended_duration: 30, difficulty: 'easy' },
  ],
  recommend: {
    route_name: '经典一日游',
    spots: [],
    total_duration: 180,
    description: '推荐路线：九龙灌浴 → 梵宫 → 灵山大佛',
  },
  popularQuestions: {
    questions: [
      { question: '灵山大佛有多少级台阶？', count: 128 },
      { question: '九龙灌浴几点表演？', count: 96 },
      { question: '梵宫里面有什么？', count: 85 },
    ],
  },
}

// ---- API 方法 ----

export const apiService = {
  /**
   * 核心对话
   * @returns {{ text, emotion, audio_url, session_id, language }}
   */
  async chat(text, sessionId = null, lang = 'zh', voicePreset = null) {
    if (USE_MOCK) return mock.chat
    try {
      const { data } = await http.post('/chat', {
        text, session_id: sessionId, lang, voice_preset: voicePreset,
      })
      return data
    } catch (e) {
      console.warn('API /chat 失败，使用 Mock:', e.message)
      return mock.chat
    }
  },

  /**
   * 流式对话 — SSE 边生成边返回
   * @param {Function} onText - 收到文字片段 (chunk)
   * @param {Function} onAudio - 收到语音 (url)
   * @param {Function} onDone - 对话结束 ({ emotion, session_id })
   * @param {Function} onError - 出错 (error)
   */
  async chatStream(text, sessionId, lang, voicePreset, { onText, onAudio, onDone, onError }) {
    if (USE_MOCK) {
      // Mock 模拟流式
      const words = mock.chat.text.split('')
      for (let i = 0; i < words.length; i += 3) {
        onText(words.slice(i, i + 3).join(''))
        await new Promise(r => setTimeout(r, 30))
      }
      if (mock.chat.audio_url) onAudio(mock.chat.audio_url)
      onDone({ emotion: mock.chat.emotion, session_id: mock.chat.session_id })
      return
    }
    try {
      const token = localStorage.getItem('admin_token') || ''
      const resp = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'x-admin-token': token,
        },
        body: JSON.stringify({ text, session_id: sessionId, lang, voice_preset: voicePreset }),
      })

      const reader = resp.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          try {
            const data = JSON.parse(line.slice(6))
            if (data.type === 'text') onText(data.content)
            else if (data.type === 'audio') onAudio(data.url)
            else if (data.type === 'done') onDone(data)
            else if (data.type === 'error') onError(data.message)
          } catch {}
        }
      }
    } catch (e) {
      console.warn('流式对话失败，降级 Mock:', e.message)
      onText(mock.chat.text)
      if (mock.chat.audio_url) onAudio(mock.chat.audio_url)
      onDone({ emotion: mock.chat.emotion, session_id: mock.chat.session_id })
    }
  },

  /**
   * 拍照识景
   */
  async vision(imageBase64, sessionId = null) {
    if (USE_MOCK) return mock.vision
    try {
      const { data } = await http.post('/vision', {
        image_base64: imageBase64,
        session_id: sessionId,
      })
      return data
    } catch (e) {
      console.warn('API /vision 失败:', e.message)
      return mock.vision
    }
  },

  /**
   * 景点列表
   */
  async getSpots() {
    if (USE_MOCK) return mock.spots
    try {
      const { data } = await http.get('/spots')
      return data
    } catch (e) {
      console.warn('API /spots 失败:', e.message)
      return mock.spots
    }
  },

  /**
   * 路线推荐
   */
  async getRecommend(preferences = [], duration = 120, difficulty = 'easy') {
    if (USE_MOCK) return mock.recommend
    try {
      const { data } = await http.get('/recommend', {
        params: {
          preferences: preferences.join(','),
          duration,
          difficulty,
        },
      })
      return data
    } catch (e) {
      console.warn('API /recommend 失败:', e.message)
      return mock.recommend
    }
  },

  /**
   * 热门问题（数据大屏接口）
   */
  async getPopularQuestions(limit = 10) {
    if (USE_MOCK) return mock.popularQuestions
    try {
      const { data } = await http.get('/admin/dashboard/popular-questions', {
        params: { limit },
      })
      return data
    } catch (e) {
      console.warn('API /popular-questions 失败:', e.message)
      return mock.popularQuestions
    }
  },

  // ── 数据大屏 ──
  async getDashboardOverview() {
    try { const { data } = await http.get('/admin/dashboard/overview'); return data }
    catch { return {} }
  },
  async getDashboardSummary() {
    try { const { data } = await http.get('/admin/dashboard/summary'); return data }
    catch { return {} }
  },
  async getDashboardTrend(days = 7) {
    try { const { data } = await http.get('/admin/dashboard/satisfaction-trend', { params: { days } }); return data }
    catch { return { dates: [], satisfaction_scores: [], interaction_counts: [] } }
  },
  async getDashboardHourly() {
    try { const { data } = await http.get('/admin/dashboard/hourly-traffic'); return data }
    catch { return { hours: [], counts: [] } }
  },
  async getDashboardPopular(limit = 10) {
    try { const { data } = await http.get('/admin/dashboard/popular-questions', { params: { limit } }); return data }
    catch { return { questions: [] } }
  },

  // ── 数字人形象 ──
  async getDigitalHumanConfig() {
    try { const { data } = await http.get('/admin/digital-human/config'); return data }
    catch { return null }
  },
  async updateDigitalHumanConfig(update) {
    const { data } = await http.put('/admin/digital-human/config', update)
    return data
  },
  async getDigitalHumanProfiles() {
    try { const { data } = await http.get('/admin/digital-human/profiles'); return data }
    catch { return {} }
  },

  // ── 游客报告 ──
  async getSentimentReport(period = 'week') {
    try { const { data } = await http.get('/admin/reports/sentiment', { params: { period } }); return data }
    catch { return {} }
  },
  async getAttentionReport(period = 'week') {
    try { const { data } = await http.get('/admin/reports/attention', { params: { period } }); return data }
    catch { return {} }
  },
  async getSuggestions() {
    try { const { data } = await http.get('/admin/reports/suggestions'); return data }
    catch { return { suggestions: [] } }
  },

  // ── 景点管理 ──
  async addSpot(spot) {
    const { data } = await http.post('/admin/spots', spot)
    return data
  },
  async deleteSpot(id) {
    const { data } = await http.delete(`/admin/spots/${id}`)
    return data
  },

  // ── 知识库管理 ──
  async listKnowledgeDocs(category = null, keyword = null) {
    try {
      const { data } = await http.get('/admin/knowledge', { params: { category, keyword } })
      return data
    } catch { return [] }
  },
  async getKnowledgeStats() {
    try { const { data } = await http.get('/admin/knowledge/stats'); return data }
    catch { return {} }
  },
  async createKnowledgeDoc(doc) {
    const { data } = await http.post('/admin/knowledge', doc)
    return data
  },
  async updateKnowledgeDoc(id, doc) {
    const { data } = await http.put(`/admin/knowledge/${id}`, doc)
    return data
  },
  async deleteKnowledgeDoc(id) {
    const { data } = await http.delete(`/admin/knowledge/${id}`)
    return data
  },
  async syncKnowledge(id) {
    const { data } = await http.post(`/admin/knowledge/${id}/sync`)
    return data
  },

  // ── 景区广播 ──
  async getBroadcasts() {
    try { const { data } = await http.get('/broadcasts'); return data }
    catch { return [] }
  },
  async listBroadcasts() {
    try { const { data } = await http.get('/admin/broadcasts'); return data }
    catch { return [] }
  },
  async createBroadcast(bc) {
    const { data } = await http.post('/admin/broadcasts', bc)
    return data
  },
  async updateBroadcast(id, bc) {
    const { data } = await http.put(`/admin/broadcasts/${id}`, bc)
    return data
  },
  async deleteBroadcast(id) {
    const { data } = await http.delete(`/admin/broadcasts/${id}`)
    return data
  },
  async toggleBroadcast(id) {
    const { data } = await http.put(`/admin/broadcasts/${id}/toggle`)
    return data
  },

  // ── 景点实时人数 ──
  async getSpotVisitors() {
    try { const { data } = await http.get('/admin/spot-visitors'); return data }
    catch { return {} }
  },
  async pingVisitor(lat, lng) {
    try { await http.post('/visitor/ping', null, { params: { lat, lng } }) }
    catch {}
  },
}
