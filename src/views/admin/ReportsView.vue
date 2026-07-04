<template>
  <div class="reports">
    <div class="tab-bar">
      <button v-for="tb in tabs" :key="tb.key" :class="['tab-btn', { active: activeTab === tb.key }]" @click="activeTab = tb.key; loadTab()">{{ tb.label }}</button>
    </div>
    <div v-if="activeTab === 'sentiment'" class="tab-content">
      <div class="report-card">
        <h3>{{ t('admin.reports.sentimentTitle') }} ({{ sentiment.period || 'week' }})</h3>
        <div class="sentiment-bars">
          <div class="sentiment-bar positive" :style="{ width: (sentiment.positive_ratio * 100 || 0) + '%' }">😊 {{ t('admin.reports.positive') }} {{ (sentiment.positive_ratio * 100 || 0).toFixed(0) }}%</div>
          <div class="sentiment-bar neutral" :style="{ width: (sentiment.neutral_ratio * 100 || 0) + '%' }">😐 {{ t('admin.reports.neutral') }} {{ (sentiment.neutral_ratio * 100 || 0).toFixed(0) }}%</div>
          <div class="sentiment-bar negative" :style="{ width: (sentiment.negative_ratio * 100 || 0) + '%' }">😞 {{ t('admin.reports.negative') }} {{ (sentiment.negative_ratio * 100 || 0).toFixed(0) }}%</div>
        </div>
        <p class="total-info">{{ t('admin.reports.totalInteractions') }}：{{ sentiment.total_interactions || 0 }}</p>
      </div>
    </div>
    <div v-if="activeTab === 'attention'" class="tab-content">
      <div class="report-card">
        <h3>{{ t('admin.reports.topCategories') }}</h3>
        <div class="category-list">
          <div v-for="(cat, i) in attention.top_categories || []" :key="i" class="category-row">
            <span class="cat-rank">#{{ i + 1 }}</span><span class="cat-name">{{ cat.category }}</span><span class="cat-count">{{ cat.count }}</span>
            <div class="cat-bar"><div class="cat-fill" :style="{ width: (cat.count / maxCatCount * 100) + '%' }"></div></div>
          </div>
        </div>
      </div>
      <div class="report-card" style="margin-top:20px">
        <h3>{{ t('admin.reports.topQuestions') }}</h3>
        <ul class="question-list">
          <li v-for="(q, i) in attention.top_questions || []" :key="i"><span class="q-rank">{{ i + 1 }}.</span> {{ q.question }}<span class="q-count">{{ q.count }}</span></li>
        </ul>
      </div>
    </div>
    <div v-if="activeTab === 'suggestions'" class="tab-content">
      <div class="report-card" v-if="suggestions.length">
        <div v-for="(s, i) in suggestions" :key="i" :class="['suggestion-item', 'priority-' + (s.priority || '中')]">
          <span class="priority-tag">{{ s.priority || '中' }}{{ t('admin.reports.priority') }}</span>
          <div class="suggestion-body"><strong>{{ s.type }}</strong><p>{{ s.content }}</p></div>
        </div>
      </div>
      <p v-else class="empty-tip">{{ t('admin.reports.noSuggestions') }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()
const tabs = computed(() => [
  { key: 'sentiment', label: t('admin.reports.sentiment') },
  { key: 'attention', label: t('admin.reports.attention') },
  { key: 'suggestions', label: t('admin.reports.suggestions') },
])
const activeTab = ref('sentiment')
const sentiment = ref({}), attention = ref({}), suggestions = ref([])
const maxCatCount = computed(() => { const cats = attention.value.top_categories || []; return Math.max(...cats.map(c => c.count), 1) })

async function loadTab() {
  if (activeTab.value === 'sentiment') sentiment.value = await apiService.getSentimentReport('week')
  else if (activeTab.value === 'attention') attention.value = await apiService.getAttentionReport('week')
  else { const res = await apiService.getSuggestions(); suggestions.value = res.suggestions || [] }
}
onMounted(() => loadTab())
</script>

<style scoped>
.reports { max-width: 840px; }
.tab-bar { display: flex; gap: 8px; margin-bottom: 20px; }
.tab-btn { padding: 10px 24px; border: 2px solid #ede3d0; background: #fff; border-radius: 8px; font-size: 14px; cursor: pointer; transition: all 0.2s; color: var(--color-brown-dark); }
.tab-btn:hover { border-color: var(--color-gold); }
.tab-btn.active { background: var(--color-brown); color: #fff; border-color: var(--color-brown); }
.report-card { background: #fff; border-radius: 12px; padding: 20px 24px; border: 1px solid #ede3d0; box-shadow: 0 2px 8px rgba(0,0,0,0.04); }
.report-card h3 { font-size: 16px; color: var(--color-brown); margin-bottom: 16px; }
.sentiment-bars { display: flex; flex-direction: column; gap: 8px; }
.sentiment-bar { padding: 8px 16px; border-radius: 8px; color: #fff; font-size: 14px; font-weight: bold; min-width: 60px; transition: width 0.6s ease; }
.sentiment-bar.positive { background: #52c41a; } .sentiment-bar.neutral { background: #faad14; } .sentiment-bar.negative { background: #ff4d4f; }
.total-info { margin-top: 12px; font-size: 13px; color: #999; }
.category-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.cat-rank { font-weight: bold; color: var(--color-gold); width: 28px; }
.cat-name { width: 80px; font-size: 14px; } .cat-count { width: 40px; font-size: 13px; color: #999; }
.cat-bar { flex: 1; height: 8px; background: #f0e8d8; border-radius: 4px; overflow: hidden; }
.cat-fill { height: 100%; background: var(--color-gold); border-radius: 4px; transition: width 0.5s ease; }
.question-list { list-style: none; }
.question-list li { padding: 8px 0; border-bottom: 1px solid #f5f0e8; display: flex; align-items: center; gap: 6px; }
.q-rank { color: var(--color-gold); font-weight: bold; } .q-count { margin-left: auto; color: #999; font-size: 13px; }
.suggestion-item { display: flex; gap: 12px; padding: 14px; margin-bottom: 10px; border-radius: 8px; border-left: 4px solid #ddd; }
.suggestion-item.priority-高 { background: #fff2f0; border-left-color: #ff4d4f; }
.suggestion-item.priority-中 { background: #fffbe6; border-left-color: #faad14; }
.suggestion-item.priority-低 { background: #f6ffed; border-left-color: #52c41a; }
.priority-tag { font-size: 12px; font-weight: bold; white-space: nowrap; padding: 2px 8px; border-radius: 4px; }
.priority-高 .priority-tag { color: #ff4d4f; background: #fff2f0; }
.priority-中 .priority-tag { color: #d48806; background: #fffbe6; }
.priority-低 .priority-tag { color: #389e0d; background: #f6ffed; }
.suggestion-body strong { display: block; margin-bottom: 4px; } .suggestion-body p { font-size: 13px; color: #666; }
.empty-tip { color: #999; text-align: center; padding: 40px; }
</style>
