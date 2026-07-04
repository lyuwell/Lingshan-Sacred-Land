import { ref, onMounted } from 'vue'

const TOKEN_KEY = 'admin_token'

export function useAuth() {
  const isLoggedIn = ref(false)
  let token = null

  function checkLogin() {
    token = localStorage.getItem(TOKEN_KEY)
    isLoggedIn.value = !!token
    return isLoggedIn.value
  }

  async function login(username, password) {
    try {
      const res = await fetch('/api/admin/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      })
      if (!res.ok) return false
      const data = await res.json()
      if (data.ok) {
        localStorage.setItem(TOKEN_KEY, data.token)
        token = data.token
        isLoggedIn.value = true
        return true
      }
      return false
    } catch (e) {
      console.error('登录请求失败:', e)
      return false
    }
  }

  function logout() {
    fetch('/api/admin/logout', {
      method: 'POST',
      headers: { 'x-admin-token': token || '' },
    })
    localStorage.removeItem(TOKEN_KEY)
    token = null
    isLoggedIn.value = false
  }

  function getToken() {
    if (!token) token = localStorage.getItem(TOKEN_KEY)
    return token
  }

  onMounted(() => checkLogin())

  return { isLoggedIn, checkLogin, login, logout, getToken }
}
