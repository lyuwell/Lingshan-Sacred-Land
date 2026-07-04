<template>
  <div class="broadcast-admin">
    <div class="add-bar">
      <input v-model="form.content" :placeholder="t('admin.broadcast.placeholder')" @keyup.enter="handleAdd" maxlength="500" />
      <select v-model.number="form.repeat_count">
        <option v-for="n in [1,2,3,5]" :key="n" :value="n">{{ t('admin.broadcast.times').replace('{n}', n) }}</option>
      </select>
      <select v-model.number="form.speed">
        <option :value="20">{{ t('admin.broadcast.fast') }}</option>
        <option :value="40">{{ t('admin.broadcast.quicker') }}</option>
        <option :value="60">{{ t('admin.broadcast.normal') }}</option>
        <option :value="100">{{ t('admin.broadcast.slow') }}</option>
        <option :value="180">{{ t('admin.broadcast.slower') }}</option>
      </select>
      <button class="btn-primary" @click="handleAdd" :disabled="!form.content.trim()">{{ t('admin.broadcast.publish') }}</button>
    </div>
    <div class="broadcast-list" v-if="list.length">
      <div v-for="b in list" :key="b.id" :class="['broadcast-row', { inactive: !b.is_active }]">
        <span class="bc-content">{{ b.content }}</span>
        <span class="bc-meta">🔁 ×{{ b.repeat_count }} | ⏱ {{ b.speed }}s | {{ b.updated_at?.slice(0, 10) }}<span v-if="!b.is_active" class="paused">{{ t('admin.broadcast.paused') }}</span></span>
        <div class="bc-actions">
          <button class="btn-sm" @click="handleToggle(b)">{{ b.is_active ? t('admin.broadcast.pause') : t('admin.broadcast.resume') }}</button>
          <button class="btn-sm btn-del" @click="handleDelete(b.id)">{{ t('admin.broadcast.del') }}</button>
        </div>
      </div>
    </div>
    <p v-else class="empty">{{ t('admin.broadcast.empty') }}</p>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()
const list = ref([]), form = reactive({ content: '', repeat_count: 3, speed: 60 })
onMounted(() => loadList())
async function loadList() { list.value = await apiService.listBroadcasts() }
async function handleAdd() { if (!form.content.trim()) return; await apiService.createBroadcast({ content: form.content.trim(), repeat_count: form.repeat_count }); form.content = ''; await loadList() }
async function handleDelete(id) { if (!confirm(t('admin.broadcast.confirmDel'))) return; await apiService.deleteBroadcast(id); await loadList() }
async function handleToggle(b) { await apiService.toggleBroadcast(b.id); await loadList() }
</script>

<style scoped>
.broadcast-admin { max-width: 800px; }
.add-bar { display: flex; gap: 10px; margin-bottom: 20px; }
.add-bar input { flex: 1; padding: 10px 14px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; outline: none; font-family: inherit; }
.add-bar input:focus { border-color: var(--color-gold); }
.add-bar select { padding: 10px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; outline: none; }
.btn-primary { padding: 10px 20px; background: var(--color-brown); color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer; white-space: nowrap; }
.btn-primary:hover { opacity: 0.9; } .btn-primary:disabled { opacity: 0.5; cursor: default; }
.broadcast-row { display: flex; align-items: center; gap: 12px; padding: 12px 16px; background: #fff; border: 1px solid #ede3d0; border-radius: 10px; margin-bottom: 8px; }
.broadcast-row.inactive { opacity: 0.5; }
.bc-content { flex: 1; font-size: 14px; color: var(--color-brown-dark); }
.bc-meta { font-size: 12px; color: #aaa; white-space: nowrap; }
.paused { color: #ff4d4f; margin-left: 6px; font-weight: bold; }
.bc-actions { display: flex; gap: 6px; }
.btn-sm { padding: 4px 10px; border: 1px solid #ddd; background: #fff; border-radius: 6px; font-size: 12px; cursor: pointer; }
.btn-sm:hover { border-color: var(--color-gold); }
.btn-del { color: #ff4d4f; border-color: #ffccc7; } .btn-del:hover { background: #ff4d4f; color: #fff; }
.empty { color: #999; text-align: center; padding: 40px; }
</style>
