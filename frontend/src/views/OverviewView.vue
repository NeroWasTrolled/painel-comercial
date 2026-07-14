<template>
  <div class="page">
    <header class="page-header">
      <div>
        <p class="page-kicker">{{ greet }}, {{ firstName }}</p>
        <h1>Visão geral</h1>
        <p class="page-lead">Receita, metas e ranking do período selecionado.</p>
      </div>
    </header>

    <PeriodFilter @change="load" />
    <p v-if="error" class="banner-error" role="alert">{{ error }}</p>

    <template v-if="loading && !metrics">
      <SkeletonBlock :rows="4" :widths="['100%', '100%', '100%', '70%']" />
    </template>
    <template v-else-if="metrics">
      <KpiCards :metrics="metrics" :refreshing="loading" />

      <EmptyState
        v-if="!metrics.sales_count"
        title="Sem vendas neste período"
        lead="Ajuste o filtro ou registre a primeira venda ao lado."
      />

      <div class="dash-grid">
        <section class="block chart-block">
          <div class="block-head">
            <h2>Receita diária</h2>
            <p>{{ formatRangeBR(from, to) }}</p>
          </div>
          <RevenueChart :series="metrics.series || []" />
        </section>
        <SaleForm :sellers="sellers" :channels="channels" @created="onCreated" />
      </div>

      <div class="dash-grid">
        <BreakdownList
          title="Por vendedor"
          subtitle="Participação no período"
          :items="metrics.by_seller || []"
        />
        <BreakdownList
          title="Por canal"
          subtitle="De onde veio a venda"
          :items="metrics.by_channel || []"
        />
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { api, getUserName } from '../api/client'
import { usePeriod } from '../composables/usePeriod'
import { useCatalogOptions } from '../composables/useCatalogOptions'
import { useToast } from '../composables/useToast'
import { formatRangeBR, greetingNow } from '../utils/dates'
import PeriodFilter from '../components/PeriodFilter.vue'
import KpiCards from '../components/KpiCards.vue'
import RevenueChart from '../components/RevenueChart.vue'
import BreakdownList from '../components/BreakdownList.vue'
import SaleForm from '../components/SaleForm.vue'
import SkeletonBlock from '../components/SkeletonBlock.vue'
import EmptyState from '../components/EmptyState.vue'

const toast = useToast()
const { from, to } = usePeriod()
const { sellers, channels, load: loadCatalog } = useCatalogOptions()
const metrics = ref(null)
const loading = ref(false)
const error = ref('')
const greet = greetingNow()
const firstName = computed(() => (getUserName() || 'operador').split(/\s+/)[0])

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [m] = await Promise.all([api.metrics(from.value, to.value), loadCatalog()])
    metrics.value = m
  } catch (e) {
    error.value = e.message || 'Erro ao carregar visão geral'
    toast.error(error.value)
  } finally {
    loading.value = false
  }
}

async function onCreated() {
  toast.success('Venda registrada')
  await load()
}

onMounted(load)
</script>
