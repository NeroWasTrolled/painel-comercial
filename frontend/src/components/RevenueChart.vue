<template>
  <div class="chart-wrap">
    <canvas ref="canvasEl"></canvas>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip } from 'chart.js'
import { formatBRL, formatDateBR } from '../utils/dates'

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip)

const props = defineProps({
  series: { type: Array, default: () => [] },
})

const canvasEl = ref(null)
let chart

function build() {
  if (!canvasEl.value) return
  const labels = props.series.map((p) => formatDateBR(p.day))
  const data = props.series.map((p) => Number(p.revenue))

  if (chart) {
    chart.data.labels = labels
    chart.data.datasets[0].data = data
    chart.update()
    return
  }

  chart = new Chart(canvasEl.value, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          data,
          backgroundColor: '#2f6b54',
          hoverBackgroundColor: '#1a3a2f',
          borderRadius: 4,
          maxBarThickness: 28,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => formatBRL(ctx.raw),
          },
        },
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: {
            maxRotation: 0,
            autoSkip: true,
            maxTicksLimit: 8,
            color: '#5a6b63',
            font: { family: 'DM Sans', size: 11 },
          },
        },
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(26, 58, 47, 0.08)' },
          ticks: {
            color: '#5a6b63',
            font: { family: 'DM Sans', size: 11 },
            callback: (v) =>
              Number(v).toLocaleString('pt-BR', {
                style: 'currency',
                currency: 'BRL',
                maximumFractionDigits: 0,
              }),
          },
        },
      },
    },
  })
}

onMounted(build)
watch(() => props.series, build, { deep: true })
onBeforeUnmount(() => {
  chart?.destroy()
  chart = null
})
</script>
