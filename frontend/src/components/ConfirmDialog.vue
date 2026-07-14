<template>
  <div
    v-if="open"
    class="modal-backdrop confirm-backdrop"
    role="presentation"
    @click.self="cancel"
  >
    <div
      ref="panel"
      class="modal confirm-modal"
      role="alertdialog"
      aria-modal="true"
      :aria-labelledby="titleId"
      :aria-describedby="descId"
    >
      <h2 :id="titleId">{{ title }}</h2>
      <p :id="descId">{{ message }}</p>
      <div class="modal-actions">
        <button type="button" class="ghost" @click="cancel">Cancelar</button>
        <button type="button" :class="{ danger: danger }" @click="accept">
          {{ confirmLabel }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onMounted, onUnmounted, ref, useId, watch } from 'vue'
import { useConfirm } from '../composables/useConfirm'
import { focusFirst, trapFocus } from '../utils/focusTrap'

const titleId = useId()
const descId = useId()
const panel = ref(null)
const { open, title, message, confirmLabel, danger, accept, cancel } = useConfirm()

function onKey(e) {
  if (!open.value) return
  trapFocus(panel.value, e)
  if (e.key === 'Escape') cancel()
  if (e.key === 'Enter' && e.target?.tagName !== 'TEXTAREA') accept()
}

onMounted(() => window.addEventListener('keydown', onKey))
onUnmounted(() => window.removeEventListener('keydown', onKey))

watch(open, async (isOpen) => {
  document.body.style.overflow = isOpen ? 'hidden' : ''
  if (isOpen) {
    await nextTick()
    focusFirst(panel.value)
  }
})
</script>
