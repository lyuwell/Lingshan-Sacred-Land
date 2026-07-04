<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-icon">🧘</div>
      <h2>{{ t('admin.login.title') }}</h2>
      <input v-model="username" :placeholder="t('admin.login.username')" @keyup.enter="handleLogin" />
      <input v-model="password" type="password" :placeholder="t('admin.login.password')" @keyup.enter="handleLogin" />
      <button @click="handleLogin" :disabled="loading">
        {{ loading ? t('admin.login.logging') : t('admin.login.login') }}
      </button>
      <p v-if="error" class="error">{{ t('admin.login.error') }}</p>
      <router-link to="/" class="back-home">{{ t('admin.login.backHome') }}</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../../composables/useAuth.js'
import { useI18n } from '../../composables/useI18n.js'

const router = useRouter()
const { login } = useAuth()
const { t } = useI18n()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function handleLogin() {
  if (!username.value || !password.value) return
  loading.value = true; error.value = ''
  try {
    const ok = await login(username.value, password.value)
    if (ok) await router.push('/admin/dashboard')
    else error.value = t('admin.login.error')
  } catch (e) {
    error.value = t('admin.login.error')
  }
  loading.value = false
}
</script>

<style scoped>
.login-page {
  display: flex; align-items: center; justify-content: center; min-height: 100vh;
  background: linear-gradient(135deg, #3e2216, #5c3e2b, #3e2216);
}
.login-card {
  background: #fffdf9; border-radius: 16px; padding: 48px 40px;
  width: 380px; text-align: center; box-shadow: 0 16px 48px rgba(0,0,0,0.3);
  border: 2px solid var(--color-gold);
}
.login-icon { font-size: 52px; margin-bottom: 12px; }
.login-card h2 { color: var(--color-brown); margin-bottom: 24px; font-size: 20px; }
.login-card input {
  width: 100%; padding: 12px 16px; margin-bottom: 14px;
  border: 1px solid #ddd; border-radius: 8px; font-size: 15px; outline: none; box-sizing: border-box;
}
.login-card input:focus { border-color: var(--color-gold); }
.login-card button {
  width: 100%; padding: 12px; background: linear-gradient(135deg, #bc8338, var(--color-brown));
  color: #fff; border: none; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; margin-top: 6px;
}
.login-card button:hover { opacity: 0.9; }
.login-card button:disabled { opacity: 0.6; cursor: default; }
.error { color: #ff4d4f; margin-top: 12px; font-size: 14px; }
.back-home { display: block; text-align: right; margin-top: 18px; color: #999; text-decoration: none; font-size: 13px; }
.back-home:hover { color: var(--color-gold); }
</style>
