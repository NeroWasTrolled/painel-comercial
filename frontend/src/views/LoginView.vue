<template>
  <div class="login-page">
    <div class="login-atmosphere" aria-hidden="true" />
    <form class="login-panel" :class="{ shake: shake }" @submit.prevent="onSubmit">
      <p class="brand">Painel Comercial</p>
      <h1>Entrar na semana</h1>
      <p class="lead">Vendas, meta e a visão do período — num só lugar.</p>

      <label for="login-username">Usuário</label>
      <input
        id="login-username"
        ref="userInput"
        v-model="username"
        autocomplete="username"
        required
        placeholder="Seu usuário"
      />

      <label for="login-password">Senha</label>
      <div class="password-field">
        <input
          id="login-password"
          v-model="password"
          :type="showPassword ? 'text' : 'password'"
          autocomplete="current-password"
          required
          placeholder="Sua senha"
        />
        <button
          type="button"
          class="ghost password-toggle"
          :aria-pressed="showPassword"
          @click="showPassword = !showPassword"
        >
          {{ showPassword ? 'Ocultar' : 'Mostrar' }}
        </button>
      </div>

      <p v-if="error" class="error" role="alert">{{ error }}</p>

      <button type="submit" :disabled="loading || !username.trim() || !password">
        {{ loading ? 'Entrando…' : 'Entrar' }}
      </button>

      <button type="button" class="ghost demo-fill" @click="fillDemo">
        Preencher credenciais demo
      </button>
      <p class="hint">Ambiente local / portfolio — credenciais no README.</p>
    </form>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, setSession } from '../api/client'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')
const showPassword = ref(false)
const shake = ref(false)
const userInput = ref(null)

onMounted(() => {
  userInput.value?.focus()
})

function fillDemo() {
  username.value = 'admin'
  password.value = 'demo1234'
  error.value = ''
  nextTick(() => userInput.value?.focus())
}

async function onSubmit() {
  loading.value = true
  error.value = ''
  try {
    const data = await api.login(username.value.trim(), password.value)
    setSession(data.access_token, data.full_name)
    router.push({ name: 'overview' })
  } catch (e) {
    error.value = e.message || 'Falha no login'
    shake.value = true
    setTimeout(() => {
      shake.value = false
    }, 420)
  } finally {
    loading.value = false
  }
}
</script>
