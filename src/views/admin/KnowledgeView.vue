<template>
  <div class="knowledge">
    <div class="stat-row" v-if="stats.total_docs">
      <span>📚 {{ t('admin.knowledge.totalDocs').replace('{n}', stats.total_docs) }}</span>
      <span>📝 {{ t('admin.knowledge.totalWords').replace('{n}', (stats.total_words || 0).toLocaleString()) }}</span>
    </div>
    <div class="toolbar">
      <input v-model="keyword" :placeholder="t('admin.knowledge.search')" @input="loadList" />
      <select v-model="filterCategory" @change="loadList">
        <option value="">{{ t('admin.knowledge.allCategory') }}</option>
        <option value="讲解词">讲解词</option><option value="文史资料">文史资料</option><option value="常见问答">常见问答</option><option value="其他">其他</option>
      </select>
      <button class="btn-add" @click="openEditor()">{{ t('admin.knowledge.newDoc') }}</button>
      <a href="http://localhost:3001" target="_blank" class="btn-anythingllm">{{ t('admin.knowledge.anythingllm') }}</a>
    </div>
    <div class="doc-list" v-if="docs.length">
      <div v-for="d in docs" :key="d.id" class="doc-card">
        <div class="doc-header"><h4>{{ d.title }}</h4><span class="doc-category">{{ d.category }}</span></div>
        <p class="doc-preview">{{ d.content.slice(0, 120) }}{{ d.content.length > 120 ? '...' : '' }}</p>
        <div class="doc-meta">
          <span>📝 {{ d.word_count }}字</span>
          <span v-if="d.source">📎 {{ d.source }}</span>
          <span v-if="d.anythingllm_doc_id">{{ t('admin.knowledge.synced') }}</span>
          <span v-else class="not-sync">{{ t('admin.knowledge.notSynced') }}</span>
        </div>
        <div class="doc-actions">
          <button class="btn-sm" @click="openEditor(d)">{{ t('admin.knowledge.edit') }}</button>
          <button class="btn-sm btn-sync" @click="handleSync(d.id)" :disabled="syncing === d.id">{{ syncing === d.id ? t('admin.knowledge.syncing') : t('admin.knowledge.sync') }}</button>
          <button class="btn-sm btn-del" @click="handleDelete(d.id)">{{ t('admin.knowledge.del') }}</button>
        </div>
      </div>
    </div>
    <p v-else class="empty-tip">{{ t('admin.knowledge.empty') }}</p>
    <!-- 弹窗 -->
    <div v-if="showEditor" class="modal-overlay" @click.self="showEditor = false">
      <div class="modal-box">
        <h3>{{ editingId ? t('admin.knowledge.editTitle') : t('admin.knowledge.newTitle') }}</h3>
        <input v-model="form.title" :placeholder="t('admin.knowledge.title')" class="form-input" />
        <select v-model="form.category" class="form-input">
          <option value="讲解词">讲解词</option><option value="文史资料">文史资料</option><option value="常见问答">常见问答</option><option value="其他">其他</option>
        </select>
        <textarea v-model="form.content" :placeholder="t('admin.knowledge.content')" rows="12" class="form-textarea"></textarea>
        <input v-model="form.source" :placeholder="t('admin.knowledge.source')" class="form-input" />
        <div class="modal-actions">
          <button class="btn-save" @click="handleSave" :disabled="saving">{{ saving ? t('admin.knowledge.saving') : t('admin.knowledge.save') }}</button>
          <button class="btn-cancel" @click="showEditor = false">{{ t('admin.knowledge.cancel') }}</button>
        </div>
        <p v-if="msg" class="toast">{{ msg }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()
const docs = ref([]), stats = ref({}), keyword = ref(''), filterCategory = ref('')
const showEditor = ref(false), editingId = ref(null), saving = ref(false), syncing = ref(null), msg = ref('')
const form = reactive({ title: '', category: '讲解词', content: '', source: '' })
onMounted(() => loadList())
async function loadList() { const [list, st] = await Promise.all([apiService.listKnowledgeDocs(filterCategory.value || null, keyword.value || null), apiService.getKnowledgeStats()]); docs.value = list || []; stats.value = st || {} }
function openEditor(doc = null) {
  if (doc) { editingId.value = doc.id; form.title = doc.title; form.category = doc.category; form.content = doc.content; form.source = doc.source || '' }
  else { editingId.value = null; form.title = ''; form.category = '讲解词'; form.content = ''; form.source = '' }
  msg.value = ''; showEditor.value = true
}
async function handleSave() { if (!form.title.trim() || !form.content.trim()) return; saving.value = true; msg.value = ''; try { if (editingId.value) await apiService.updateKnowledgeDoc(editingId.value, { ...form }); else await apiService.createKnowledgeDoc({ ...form }); showEditor.value = false; await loadList() } catch (e) { msg.value = t('admin.knowledge.saveFail') + ': ' + e.message }; saving.value = false }
async function handleSync(id) { syncing.value = id; try { await apiService.syncKnowledge(id); await loadList() } catch (e) { alert('Sync failed: ' + e.message) }; syncing.value = null }
async function handleDelete(id) { if (!confirm(t('admin.knowledge.confirmDel'))) return; await apiService.deleteKnowledgeDoc(id); await loadList() }
</script>

<style scoped>
.knowledge { max-width: 900px; display: flex; flex-direction: column; gap: 16px; }
.stat-row { display: flex; gap: 24px; padding: 12px 20px; background: #fff; border-radius: 10px; border: 1px solid #ede3d0; font-size: 14px; color: var(--color-brown-dark); }
.stat-row strong { color: var(--color-brown); }
.toolbar { display: flex; gap: 10px; align-items: center; }
.toolbar input, .toolbar select { padding: 8px 14px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; outline: none; font-family: inherit; }
.toolbar input { flex: 1; }
.toolbar input:focus, .toolbar select:focus { border-color: var(--color-gold); }
.btn-add { padding: 8px 20px; background: var(--color-brown); color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer; white-space: nowrap; }
.btn-add:hover { opacity: 0.9; }
.btn-anythingllm { padding: 8px 20px; background: linear-gradient(135deg, #6c5ce7, #4834d4); color: #fff; text-decoration: none; border-radius: 8px; font-size: 14px; font-weight: bold; white-space: nowrap; transition: opacity 0.2s; }
.btn-anythingllm:hover { opacity: 0.85; }
.doc-list { display: flex; flex-direction: column; gap: 12px; }
.doc-card { background: #fff; border-radius: 10px; padding: 16px 20px; border: 1px solid #ede3d0; box-shadow: 0 2px 6px rgba(0,0,0,0.03); }
.doc-header { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.doc-header h4 { font-size: 15px; color: var(--color-brown); flex: 1; }
.doc-category { font-size: 12px; background: #fff9e8; color: var(--color-brown); padding: 2px 10px; border-radius: 10px; }
.doc-preview { font-size: 13px; color: #888; margin-bottom: 8px; line-height: 1.5; }
.doc-meta { display: flex; gap: 14px; font-size: 12px; color: #bbb; margin-bottom: 8px; }
.not-sync { color: #faad14; }
.doc-actions { display: flex; gap: 8px; }
.btn-sm { padding: 4px 12px; border: 1px solid #ddd; background: #fff; border-radius: 6px; font-size: 13px; cursor: pointer; transition: all 0.2s; }
.btn-sm:hover { border-color: var(--color-gold); }
.btn-sync { background: #fff9e8; border-color: var(--color-gold); color: var(--color-brown); }
.btn-sync:hover { background: var(--color-gold); color: #fff; }
.btn-del { color: #ff4d4f; border-color: #ffccc7; } .btn-del:hover { background: #ff4d4f; color: #fff; border-color: #ff4d4f; }
.empty-tip { text-align: center; color: #999; padding: 40px; }
.modal-overlay { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal-box { background: #fff; border-radius: 14px; padding: 28px 32px; width: 640px; max-height: 85vh; overflow-y: auto; box-shadow: 0 12px 40px rgba(0,0,0,0.15); }
.modal-box h3 { color: var(--color-brown); margin-bottom: 16px; }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; margin-bottom: 10px; outline: none; font-family: inherit; }
.form-input:focus { border-color: var(--color-gold); }
.form-textarea { width: 100%; resize: vertical; font-family: inherit; padding: 10px 14px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; margin-bottom: 10px; outline: none; line-height: 1.7; }
.form-textarea:focus { border-color: var(--color-gold); }
.modal-actions { display: flex; gap: 10px; margin-top: 8px; }
.btn-save { padding: 10px 28px; background: var(--color-brown); color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer; }
.btn-save:hover { opacity: 0.9; } .btn-save:disabled { opacity: 0.6; }
.btn-cancel { padding: 10px 28px; border: 1px solid #ddd; background: #fff; border-radius: 8px; font-size: 14px; cursor: pointer; }
.toast { font-size: 13px; color: var(--color-brown); margin-top: 8px; }
</style>
