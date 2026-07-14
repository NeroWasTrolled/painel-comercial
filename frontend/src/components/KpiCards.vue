<template>
  <div class="kpi-row" :class="{ 'is-refreshing': refreshing }">
    <article class="kpi">
      <p class="kpi-label">Receita do período</p>
      <p class="kpi-value">{{ formatBRL(metrics?.revenue) }}</p>
    </article>
    <article class="kpi">
      <p class="kpi-label">Vendas</p>
      <p class="kpi-value">{{ metrics?.sales_count ?? '—' }}</p>
    </article>
    <article class="kpi">
      <p class="kpi-label">Ticket médio</p>
      <p class="kpi-value">{{ formatBRL(metrics?.average_ticket) }}</p>
    </article>
    <article class="kpi kpi-goal" :class="toneClass(weekPct)">
      <p class="kpi-label">Meta semanal</p>
      <p class="kpi-value">{{ weekPct }}%</p>
      <div
        class="progress-track"
        role="progressbar"
        :aria-valuenow="weekPct"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-label="`Progresso semanal ${weekPct}%`"
      >
        <div class="progress-fill" :style="{ width: `${Math.min(weekPct, 100)}%` }" />
      </div>
      <p class="kpi-sub">
        {{ formatBRL(metrics?.week_revenue) }} de {{ formatBRL(metrics?.weekly_goal) }}
        <span class="kpi-tone">· {{ toneLabel(weekPct) }}</span>
      </p>
    </article>
    <article class="kpi kpi-month" :class="toneClass(monthPct)">
      <p class="kpi-label">Meta mensal</p>
      <p class="kpi-value">{{ monthPct }}%</p>
      <div
        class="progress-track"
        role="progressbar"
        :aria-valuenow="monthPct"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-label="`Progresso mensal ${monthPct}%`"
      >
        <div class="progress-fill month" :style="{ width: `${Math.min(monthPct, 100)}%` }" />
      </div>
      <p class="kpi-sub">
        {{ formatBRL(metrics?.month_revenue) }} de {{ formatBRL(metrics?.monthly_goal) }}
        <span class="kpi-tone">· {{ toneLabel(monthPct) }}</span>
      </p>
    </article>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { formatBRL } from '../utils/dates'

const props = defineProps({
  metrics: { type: Object, default: null },
  refreshing: { type: Boolean, default: false },
})

const weekPct = computed(() => Number(props.metrics?.goal_progress_pct ?? 0))
const monthPct = computed(() => Number(props.metrics?.month_goal_progress_pct ?? 0))

function toneClass(pct) {
  if (pct >= 100) return 'tone-ok'
  if (pct >= 60) return 'tone-mid'
  return 'tone-low'
}

function toneLabel(pct) {
  if (pct >= 100) return 'meta batida'
  if (pct >= 60) return 'no ritmo'
  return 'abaixo da meta'
}
</script>
