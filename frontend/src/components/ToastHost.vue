<template>
  <div
    v-if="visible"
    class="toast"
    :class="kind"
    :role="kind === 'error' ? 'alert' : 'status'"
    aria-live="polite"
  >
    <span>{{ message }}</span>
    <button type="button" class="toast-close" aria-label="Fechar aviso" @click="dismiss">
      ×
    </button>
  </div>
</template>

<script setup>
import { useToast } from '../composables/useToast'

const { message, kind, visible, dismiss } = useToast()
</script>
