import { onMounted, onUnmounted, ref } from 'vue'

const API_BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

export function useApiHealth(intervalMs = 20000) {
  const online = ref(true)
  const checking = ref(false)
  let timer

  async function check() {
    checking.value = true
    try {
      const res = await fetch(`${API_BASE}/api/health`, { method: 'GET' })
      online.value = res.ok
    } catch {
      online.value = false
    } finally {
      checking.value = false
    }
  }

  onMounted(() => {
    check()
    timer = setInterval(check, intervalMs)
    window.addEventListener('online', check)
    window.addEventListener('offline', () => {
      online.value = false
    })
  })

  onUnmounted(() => {
    clearInterval(timer)
    window.removeEventListener('online', check)
  })

  return { online, checking, check }
}
