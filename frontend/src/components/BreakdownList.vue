<template>
  <section class="block">
    <div class="block-head">
      <h2>{{ title }}</h2>
      <p>{{ subtitle }}</p>
    </div>
    <ul v-if="items.length" class="breakdown-list">
      <li v-for="item in items" :key="item.name">
        <div class="breakdown-top">
          <strong>{{ item.name }}</strong>
          <span>{{ formatBRL(item.revenue) }} · {{ item.sales_count }} vendas</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill" :style="{ width: `${Math.min(item.share_pct, 100)}%` }" />
        </div>
        <p class="breakdown-share">{{ item.share_pct }}% do período</p>
      </li>
    </ul>
    <p v-else class="empty-inline">Sem dados neste período.</p>
  </section>
</template>

<script setup>
import { formatBRL } from '../utils/dates'

defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  items: { type: Array, default: () => [] },
})
</script>
