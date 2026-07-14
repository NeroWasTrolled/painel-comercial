import { ref } from 'vue'

const message = ref('')
const kind = ref('ok')
const visible = ref(false)
let timer

export function useToast() {
  function dismiss() {
    visible.value = false
    clearTimeout(timer)
  }

  function show(text, type = 'ok', ms = 2800) {
    message.value = text
    kind.value = type
    visible.value = true
    clearTimeout(timer)
    timer = setTimeout(dismiss, ms)
  }

  function success(text) {
    show(text, 'ok')
  }

  function error(text) {
    show(text, 'error', 4500)
  }

  return { message, kind, visible, show, success, error, dismiss }
}
