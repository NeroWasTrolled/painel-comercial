<template>
  <div class="app-shell">
    <a class="skip-link" href="#main-content">Ir para conteúdo</a>
    <ApiStatusBanner />
    <header class="shell-header">
      <div class="shell-brand">
        <div class="shell-avatar" aria-hidden="true">{{ initials }}</div>
        <div>
          <p class="brand-sm">Painel Comercial</p>
          <p class="shell-user">{{ userName || 'Operador' }}</p>
        </div>
      </div>
      <nav class="shell-nav shell-nav-desktop" aria-label="Principal">
        <RouterLink v-for="item in nav" :key="item.name" :to="{ name: item.name }">
          {{ item.label }}
        </RouterLink>
      </nav>
      <button type="button" class="ghost shell-logout" @click="logout">Sair</button>
    </header>

    <main id="main-content" class="shell-main" tabindex="-1">
      <RouterView v-slot="{ Component, route }">
        <Transition name="page" mode="out-in">
          <component :is="Component" :key="route.name" />
        </Transition>
      </RouterView>
    </main>

    <nav class="shell-nav-mobile" aria-label="Principal">
      <RouterLink v-for="item in nav" :key="item.name" :to="{ name: item.name }">
        <span class="nav-ico" aria-hidden="true">{{ item.icon }}</span>
        <span>{{ item.short }}</span>
      </RouterLink>
    </nav>

    <ToastHost />
    <ConfirmDialog />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { clearSession, getUserName } from '../api/client'
import ToastHost from '../components/ToastHost.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import ApiStatusBanner from '../components/ApiStatusBanner.vue'
import { useConfirm } from '../composables/useConfirm'

const router = useRouter()
const confirm = useConfirm()
const userName = getUserName()

const nav = [
  { name: 'overview', label: 'Visão geral', short: 'Geral', icon: '◉' },
  { name: 'sales', label: 'Vendas', short: 'Vendas', icon: '▣' },
  { name: 'goals', label: 'Metas', short: 'Metas', icon: '◎' },
  { name: 'catalogs', label: 'Catálogos', short: 'Catálogo', icon: '▤' },
]

const initials = computed(() => {
  const parts = (userName || 'OP').trim().split(/\s+/).filter(Boolean)
  if (!parts.length) return 'OP'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return `${parts[0][0]}${parts[1][0]}`.toUpperCase()
})

async function logout() {
  const ok = await confirm.ask({
    title: 'Sair do painel?',
    message: 'Você precisará entrar de novo para ver vendas e metas.',
    confirmLabel: 'Sair',
    danger: true,
  })
  if (!ok) return
  clearSession()
  router.push({ name: 'login' })
}
</script>
