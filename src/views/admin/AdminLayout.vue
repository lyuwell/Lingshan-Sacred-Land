<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="sidebar-logo">{{ t('admin.logo') }}</div>
      <nav class="sidebar-nav">
        <router-link v-for="item in menuItems" :key="item.path" :to="item.path" class="nav-item">
          <span class="nav-label">{{ item.label }}</span>
          <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
        </router-link>
      </nav>
      <div class="sidebar-footer">
        <a href="/" class="back-link">{{ t('admin.backToSite') }}</a>
      </div>
    </aside>
    <main class="admin-main">
      <header class="admin-topbar">
        <h1>{{ pageTitle }}</h1>
        <div class="topbar-right">
          <span class="topbar-time">{{ now }}</span>
          <button class="lang-btn" @click="toggleLang">{{ t('admin.langSwitch') }}</button>
        </div>
      </header>
      <div class="admin-content">
        <router-view :key="$route.fullPath" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../../composables/useI18n.js'

const route = useRoute()
const { lang, t, setLang } = useI18n()

function toggleLang() { setLang(lang.value === 'zh' ? 'en' : 'zh') }

const pageTitle = computed(() => route.meta?.title || '管理后台')

const menuItems = computed(() => [
  { path: '/admin/dashboard', icon: '📊', label: t('admin.menu.dashboard') },
  { path: '/admin/digital-human', icon: '🤖', label: t('admin.menu.digitalHuman') },
  { path: '/admin/reports', icon: '📋', label: t('admin.menu.reports') },
  { path: '/admin/spots', icon: '🏔️', label: t('admin.menu.spots') },
  { path: '/admin/knowledge', icon: '📚', label: t('admin.menu.knowledge') },
  { path: '/admin/broadcasts', icon: '📢', label: t('admin.menu.broadcasts') },
  { path: '/admin/spot-visitors', icon: '👥', label: t('admin.menu.spotVisitors') },
])

const now = ref('')
let clock = null
onMounted(() => {
  clock = setInterval(() => {
    now.value = new Date().toLocaleString(lang.value === 'zh' ? 'zh-CN' : 'en-US')
  }, 1000)
})
onUnmounted(() => clearInterval(clock))
</script>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; }
.admin-sidebar {
  width: 220px; background: linear-gradient(180deg, #3e2216, #5c3e2b);
  color: #fff; display: flex; flex-direction: column; flex-shrink: 0;
}
.sidebar-logo {
  padding: 24px 20px; font-size: 18px; font-weight: bold;
  border-bottom: 1px solid rgba(255,255,255,0.1); text-align: center;
}
.sidebar-nav { flex: 1; padding: 12px 0; }
.nav-item {
  display: flex; align-items: center; gap: 10px; padding: 14px 20px;
  color: rgba(255,255,255,0.75); text-decoration: none; transition: all 0.2s;
  border-left: 3px solid transparent; font-size: 15px;
}
.nav-item:hover { background: rgba(255,255,255,0.08); color: #fff; }
.nav-item.router-link-active {
  background: rgba(230,184,104,0.15); color: var(--color-gold);
  border-left-color: var(--color-gold);
}
.nav-icon { font-size: 18px; }
.nav-badge {
  margin-left: auto; background: var(--color-gold); color: #3e2216;
  font-size: 11px; padding: 2px 8px; border-radius: 10px; font-weight: bold;
}
.sidebar-footer { padding: 16px 20px; border-top: 1px solid rgba(255,255,255,0.1); }
.back-link { color: rgba(255,255,255,0.5); text-decoration: none; font-size: 13px; }
.back-link:hover { color: var(--color-gold); }
.admin-main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.admin-topbar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 32px; background: #fff; border-bottom: 1px solid #e8ddcc;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.admin-topbar h1 { font-size: 20px; color: var(--color-brown); }
.topbar-time { color: #999; font-size: 13px; }
.lang-btn {
  margin-left: 12px; padding: 6px 16px; border: 1px solid var(--color-gold);
  background: #fff; color: var(--color-brown); border-radius: 6px;
  font-size: 13px; cursor: pointer; transition: all 0.2s;
}
.lang-btn:hover { background: var(--color-gold); color: #fff; }
.admin-content { flex: 1; padding: 24px 32px; overflow-y: auto; }
</style>
