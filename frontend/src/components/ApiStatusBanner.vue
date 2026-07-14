<template>
  <div v-if="!online" class="api-banner" role="alert">
    <p>Não foi possível falar com a API. Verifique se o backend está no ar e tente de novo.</p>
    <button type="button" class="ghost" :disabled="checking" @click="check">
      {{ checking ? 'Verificando…' : 'Tentar novamente' }}
    </button>
  </div>
</template>

<script setup>
import { useApiHealth } from '../composables/useApiHealth'

const { online, checking, check } = useApiHealth()
</script>
