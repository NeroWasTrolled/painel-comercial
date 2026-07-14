<template>
  <div class="page">
    <header class="page-header">
      <div>
        <h1>Vendas</h1>
        <p class="page-lead">Filtre, edite, exclua e exporte o período.</p>
      </div>
      <div class="page-actions">
        <button type="button" class="ghost" :disabled="loading" @click="exportCsv">
          Exportar CSV
        </button>
        <button type="button" @click="openCreate">Nova venda</button>
      </div>
    </header>

    <PeriodFilter @change="onPeriodChange" />

    <form class="filters-bar" @submit.prevent="reload(1)">
      <label>
        Busca
        <input
          v-model="qInput"
          type="search"
          placeholder="Cliente, vendedor ou observação"
          @input="onSearchInput"
        />
      </label>
      <label>
        Vendedor
        <select v-model="seller" @change="reload(1)">
          <option value="">Todos</option>
          <option v-for="s in sellers" :key="s" :value="s">{{ s }}</option>
        </select>
      </label>
      <label>
        Canal
        <select v-model="channel" @change="reload(1)">
          <option value="">Todos</option>
          <option v-for="c in channels" :key="c" :value="c">{{ c }}</option>
        </select>
      </label>
      <button type="submit" class="ghost">Filtrar</button>
    </form>

    <p v-if="error" class="banner-error" role="alert">{{ error }}</p>
    <SkeletonBlock v-if="loading && !sales.length" :rows="5" />
    <SalesTable
      v-else
      :sales="sales"
      :total="total"
      :page="page"
      :pages="pages"
      :loading="loading"
      @edit="openEdit"
      @delete="confirmDelete"
      @page="reload"
    />

    <SaleModal
      v-if="modalOpen"
      :sale="editing"
      :sellers="sellers"
      :channels="channels"
      @close="modalOpen = false"
      @saved="onSaved"
    />
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { api } from '../api/client'
import { usePeriod } from '../composables/usePeriod'
import { useCatalogOptions } from '../composables/useCatalogOptions'
import { useToast } from '../composables/useToast'
import { useConfirm } from '../composables/useConfirm'
import { useDebounceFn } from '../composables/useDebounceFn'
import PeriodFilter from '../components/PeriodFilter.vue'
import SalesTable from '../components/SalesTable.vue'
import SaleModal from '../components/SaleModal.vue'
import SkeletonBlock from '../components/SkeletonBlock.vue'

const toast = useToast()
const confirm = useConfirm()
const { from, to } = usePeriod()
const { sellers, channels, load: loadMeta } = useCatalogOptions()
const sales = ref([])
const total = ref(0)
const page = ref(1)
const pages = ref(1)
const qInput = ref('')
const q = ref('')
const seller = ref('')
const channel = ref('')
const loading = ref(false)
const error = ref('')
const modalOpen = ref(false)
const editing = ref(null)

const applySearch = useDebounceFn(() => {
  q.value = qInput.value.trim()
  reload(1)
}, 400)

function onSearchInput() {
  applySearch()
}

async function reload(nextPage = page.value) {
  loading.value = true
  error.value = ''
  page.value = nextPage
  try {
    const data = await api.sales({
      from: from.value,
      to: to.value,
      seller: seller.value || undefined,
      channel: channel.value || undefined,
      q: q.value || undefined,
      page: page.value,
      page_size: 15,
    })
    sales.value = data.items
    total.value = data.total
    pages.value = data.pages
  } catch (e) {
    error.value = e.message || 'Erro ao listar vendas'
    toast.error(error.value)
  } finally {
    loading.value = false
  }
}

function onPeriodChange() {
  reload(1)
}

function openCreate() {
  editing.value = null
  modalOpen.value = true
}

function openEdit(sale) {
  editing.value = sale
  modalOpen.value = true
}

async function confirmDelete(sale) {
  const ok = await confirm.ask({
    title: 'Excluir venda?',
    message: `A venda de ${sale.client_name} será removida. Essa ação não pode ser desfeita.`,
    confirmLabel: 'Excluir',
    danger: true,
  })
  if (!ok) return
  try {
    await api.deleteSale(sale.id)
    toast.success('Venda excluída')
    await reload(page.value)
  } catch (e) {
    error.value = e.message || 'Erro ao excluir'
    toast.error(error.value)
  }
}

async function onSaved() {
  const wasEdit = Boolean(editing.value)
  modalOpen.value = false
  toast.success(wasEdit ? 'Venda atualizada' : 'Venda registrada')
  await loadMeta()
  await reload(page.value)
}

async function exportCsv() {
  try {
    const blob = await api.exportSales({
      from: from.value,
      to: to.value,
      seller: seller.value || undefined,
      channel: channel.value || undefined,
      q: q.value || undefined,
    })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `vendas_${from.value}_${to.value}.csv`
    a.click()
    URL.revokeObjectURL(url)
    toast.success('CSV exportado')
  } catch (e) {
    error.value = e.message || 'Erro ao exportar'
    toast.error(error.value)
  }
}

onMounted(async () => {
  try {
    await loadMeta()
  } catch {
  }
  await reload(1)
})

onUnmounted(() => {
  applySearch.cancel()
})
</script>
