<template>
  <div class="page">
    <header class="page-header">
      <div>
        <h1>Catálogos</h1>
        <p class="page-lead">Vendedores e canais ativos — sem listas fixas no código.</p>
      </div>
    </header>

    <div class="catalog-tabs" role="tablist">
      <button
        type="button"
        role="tab"
        :class="{ active: kind === 'seller' }"
        :aria-selected="kind === 'seller'"
        @click="switchKind('seller')"
      >
        Vendedores
      </button>
      <button
        type="button"
        role="tab"
        :class="{ active: kind === 'channel' }"
        :aria-selected="kind === 'channel'"
        @click="switchKind('channel')"
      >
        Canais
      </button>
    </div>

    <section class="block">
      <form class="catalog-form" @submit.prevent="create">
        <label class="grow">
          Novo {{ kind === 'seller' ? 'vendedor' : 'canal' }}
          <input v-model="name" type="text" maxlength="80" required placeholder="Nome" />
        </label>
        <button type="submit" :disabled="saving">{{ saving ? 'Salvando…' : 'Adicionar' }}</button>
      </form>

      <p v-if="loading" class="banner-muted">Carregando…</p>
      <EmptyState
        v-else-if="!items.length"
        title="Nenhum item ativo"
        lead="Adicione o primeiro — ou registre uma venda com um nome novo."
      />
      <ul v-else class="catalog-list">
        <li v-for="item in items" :key="item.id">
          <span>{{ item.name }}</span>
          <button type="button" class="ghost danger-ghost" :disabled="busyId === item.id" @click="deactivate(item)">
            Desativar
          </button>
        </li>
      </ul>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api/client'
import { useToast } from '../composables/useToast'
import { useConfirm } from '../composables/useConfirm'
import EmptyState from '../components/EmptyState.vue'

const toast = useToast()
const confirm = useConfirm()
const kind = ref('seller')
const items = ref([])
const name = ref('')
const loading = ref(false)
const saving = ref(false)
const busyId = ref(null)

async function load() {
  loading.value = true
  try {
    items.value = await api.listCatalog(kind.value)
  } catch (e) {
    toast.error(e.message || 'Erro ao carregar catálogo')
  } finally {
    loading.value = false
  }
}

function switchKind(next) {
  kind.value = next
  name.value = ''
  load()
}

async function create() {
  saving.value = true
  try {
    await api.createCatalogItem(kind.value, name.value.trim())
    name.value = ''
    toast.success('Item adicionado')
    await load()
  } catch (e) {
    toast.error(e.message || 'Erro ao adicionar')
  } finally {
    saving.value = false
  }
}

async function deactivate(item) {
  const ok = await confirm.ask({
    title: 'Desativar item?',
    message: `"${item.name}" deixa de aparecer nas opções. Vendas antigas continuam com o nome original.`,
    confirmLabel: 'Desativar',
    danger: true,
  })
  if (!ok) return
  busyId.value = item.id
  try {
    await api.deactivateCatalogItem(kind.value, item.id)
    toast.success('Item desativado')
    await load()
  } catch (e) {
    toast.error(e.message || 'Erro ao desativar')
  } finally {
    busyId.value = null
  }
}

onMounted(load)
</script>
