import { ref } from 'vue'

const open = ref(false)
const title = ref('')
const message = ref('')
const confirmLabel = ref('Confirmar')
const danger = ref(false)
let resolveFn = null

export function useConfirm() {
  function ask(options = {}) {
    title.value = options.title || 'Confirmar ação'
    message.value = options.message || 'Deseja continuar?'
    confirmLabel.value = options.confirmLabel || 'Confirmar'
    danger.value = Boolean(options.danger)
    open.value = true
    return new Promise((resolve) => {
      resolveFn = resolve
    })
  }

  function accept() {
    open.value = false
    resolveFn?.(true)
    resolveFn = null
  }

  function cancel() {
    open.value = false
    resolveFn?.(false)
    resolveFn = null
  }

  return {
    open,
    title,
    message,
    confirmLabel,
    danger,
    ask,
    accept,
    cancel,
  }
}
