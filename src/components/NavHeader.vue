<template>
  <header class="page-header">
    <div class="nav-buttons-group">
      <div
        v-for="item in items"
        :key="item.id"
        :class="['nav-item-btn', 'animate-nav-bounce', currentTab === item.id ? 'btn-active' : 'btn-normal']"
        @click="$emit('nav-click', item.id)"
      >
        <span class="ico-left">{{ item.iconLeft }}</span>
        <span class="nav-txt">{{ item.name }}</span>
        <span class="ico-right">{{ item.iconRight }}</span>
      </div>
    </div>
    <div class="notice-bell-btn animate-nav-bounce">{{ noticeIcon }}</div>
  </header>
</template>

<script setup>
defineProps({
  items: { type: Array, required: true },
  currentTab: { type: String, default: '' },
  noticeIcon: { type: String, default: '🔔' }
})

defineEmits(['nav-click'])
</script>

<style scoped>
.page-header {
  position: absolute; top: 24px; left: 0; width: 100%; padding: 0 4%;
  box-sizing: border-box; z-index: 10; display: flex;
  justify-content: center; align-items: center;
}
.nav-buttons-group { display: flex; gap: 12px; }
.nav-item-btn {
  display: flex; align-items: center; justify-content: center; gap: 6px;
  padding: 10px 14px; min-width: 130px; font-size: 16px; font-weight: bold;
  border-radius: 16px; border: 2.5px solid #e6b868; cursor: pointer;
  box-shadow: 0 4px 10px rgba(0,0,0,0.12); white-space: nowrap; overflow: hidden;
}
.nav-txt { white-space: nowrap; }
.ico-left, .ico-right { font-size: 16px; flex-shrink: 0; }
.btn-normal { background: #fff9e8; color: #834920; }
.btn-active {
  background: linear-gradient(180deg, #bc8338, #9b6322); color: #ffffff;
  text-shadow: 1px 1px 3px rgba(0,0,0,0.3);
}
.notice-bell-btn {
  position: absolute; right: 4%; width: 44px; height: 44px;
  background: #fff9e8; border: 2.5px solid #e6b868; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; cursor: pointer; box-shadow: 0 4px 10px rgba(0,0,0,0.12);
}
.animate-nav-bounce {
  transition: transform 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
.animate-nav-bounce:hover { transform: translateY(-2px) scale(1.02); }
</style>
