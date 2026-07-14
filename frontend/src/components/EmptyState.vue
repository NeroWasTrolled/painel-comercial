<template>
  <div class="empty-state">
    <p class="empty-title">{{ title }}</p>
    <p class="empty-lead">{{ lead }}</p>
    <slot />
  </div>
</template>

<script setup>
defineProps({
  title: { type: String, required: true },
  lead: { type: String, default: '' },
})
</script>
