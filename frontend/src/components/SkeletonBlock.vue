<template>
  <div class="skeleton-stack" :aria-busy="true" aria-label="Carregando">
    <div v-for="n in rows" :key="n" class="skeleton-line" :style="{ width: widths[n - 1] || '100%' }" />
  </div>
</template>

<script setup>
defineProps({
  rows: { type: Number, default: 3 },
  widths: { type: Array, default: () => ['100%', '88%', '72%'] },
})
</script>
