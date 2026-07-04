<template>
  <div class="spots-manage">
    <div class="add-form">
      <h3>{{ t('admin.spots.addTitle') }}</h3>
      <div class="form-grid">
        <input v-model="addForm.name" :placeholder="t('admin.spots.name')" />
        <input v-model="addForm.category" :placeholder="t('admin.spots.category')" />
        <input v-model.number="addForm.duration" :placeholder="t('admin.spots.duration')" type="number" />
        <select v-model="addForm.difficulty">
          <option value="easy">{{ t('admin.spots.easy') }}</option>
          <option value="medium">{{ t('admin.spots.medium') }}</option>
          <option value="hard">{{ t('admin.spots.hard') }}</option>
        </select>
        <input v-model="addForm.tags" :placeholder="t('admin.spots.tags')" />
      </div>
      <textarea v-model="addForm.description" :placeholder="t('admin.spots.description')" rows="2"></textarea>
      <button class="add-btn" @click="handleAdd" :disabled="adding">{{ adding ? t('admin.spots.adding') : t('admin.spots.add') }}</button>
      <p v-if="addMsg" class="toast">{{ addMsg }}</p>
    </div>
    <div class="spot-list">
      <h3>{{ t('admin.spots.listTitle') }}（{{ spots.length }}）</h3>
      <table v-if="spots.length">
        <thead><tr><th>{{ t('admin.spots.name') }}</th><th>{{ t('admin.spots.category') }}</th><th>{{ t('admin.spots.duration') }}</th><th>{{ t('admin.spots.difficulty') }}</th><th>{{ t('admin.spots.tags') }}</th><th></th></tr></thead>
        <tbody>
          <tr v-for="s in spots" :key="s.id">
            <td class="spot-name">{{ s.name }}</td>
            <td><span class="cat-tag">{{ s.category }}</span></td>
            <td>{{ s.recommended_duration }}min</td>
            <td>{{ { easy: t('admin.spots.easy'), medium: t('admin.spots.medium'), hard: t('admin.spots.hard') }[s.difficulty] || s.difficulty }}</td>
            <td>{{ (s.tags || []).join(', ') }}</td>
            <td><button class="del-btn" @click="handleDelete(s.id)">{{ t('admin.spots.del') }}</button></td>
          </tr>
        </tbody>
      </table>
      <p v-else class="empty-tip">{{ t('admin.spots.empty') }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()
const spots = ref([]), adding = ref(false), addMsg = ref('')
const addForm = reactive({ name: '', category: '', duration: 30, difficulty: 'easy', tags: '', description: '' })
onMounted(async () => { spots.value = await apiService.getSpots() })

async function handleAdd() {
  if (!addForm.name.trim()) return
  adding.value = true; addMsg.value = ''
  try {
    await apiService.addSpot({ name: addForm.name, category: addForm.category || 'Uncategorized', recommended_duration: addForm.duration || 30, difficulty: addForm.difficulty, tags: addForm.tags.split(',').map(t => t.trim()).filter(Boolean), description: addForm.description })
    addMsg.value = t('admin.spots.addOk')
    Object.assign(addForm, { name: '', category: '', duration: 30, difficulty: 'easy', tags: '', description: '' })
    spots.value = await apiService.getSpots()
  } catch (e) { addMsg.value = t('admin.spots.addFail') + ': ' + e.message }
  adding.value = false; setTimeout(() => addMsg.value = '', 3000)
}
async function handleDelete(id) { if (!confirm(t('admin.spots.confirmDel'))) return; await apiService.deleteSpot(id); spots.value = await apiService.getSpots() }
</script>

<style scoped>
.spots-manage { max-width: 900px; display: flex; flex-direction: column; gap: 24px; }
.add-form, .spot-list { background: #fff; border-radius: 12px; padding: 20px 24px; border: 1px solid #ede3d0; box-shadow: 0 2px 8px rgba(0,0,0,0.04); }
.add-form h3, .spot-list h3 { font-size: 16px; color: var(--color-brown); margin-bottom: 14px; }
.form-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 10px; }
.form-grid input, .form-grid select, textarea { padding: 8px 12px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; outline: none; font-family: inherit; }
.form-grid input:focus, textarea:focus { border-color: var(--color-gold); }
textarea { width: 100%; resize: vertical; margin-bottom: 10px; }
.add-btn { padding: 10px 24px; background: var(--color-brown); color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer; }
.add-btn:hover { opacity: 0.9; }
.toast { font-size: 14px; color: var(--color-brown); margin-top: 8px; }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; padding: 10px 12px; border-bottom: 2px solid #ede3d0; color: #999; font-size: 13px; }
td { padding: 10px 12px; border-bottom: 1px solid #f5f0e8; font-size: 14px; }
.spot-name { font-weight: bold; color: var(--color-brown); }
.cat-tag { background: #fff9e8; color: var(--color-brown); padding: 2px 10px; border-radius: 10px; font-size: 12px; }
.del-btn { padding: 4px 14px; background: #fff1f0; color: #ff4d4f; border: 1px solid #ffccc7; border-radius: 6px; font-size: 13px; cursor: pointer; }
.del-btn:hover { background: #ff4d4f; color: #fff; }
.empty-tip { color: #999; text-align: center; padding: 30px; }
</style>
