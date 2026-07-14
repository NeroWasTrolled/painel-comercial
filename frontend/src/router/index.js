import { createRouter, createWebHistory } from 'vue-router'
import { isAuthenticated } from '../api/client'
import LoginView from '../views/LoginView.vue'
import AppLayout from '../layouts/AppLayout.vue'
import OverviewView from '../views/OverviewView.vue'
import SalesView from '../views/SalesView.vue'
import GoalsView from '../views/GoalsView.vue'
import CatalogsView from '../views/CatalogsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView, meta: { guest: true } },
    {
      path: '/',
      component: AppLayout,
      meta: { requiresAuth: true },
      children: [
        { path: '', name: 'overview', component: OverviewView },
        { path: 'vendas', name: 'sales', component: SalesView },
        { path: 'metas', name: 'goals', component: GoalsView },
        { path: 'catalogos', name: 'catalogs', component: CatalogsView },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !isAuthenticated()) {
    return { name: 'login' }
  }
  if (to.matched.some((r) => r.meta.requiresAuth) && !isAuthenticated()) {
    return { name: 'login' }
  }
  if (to.meta.guest && isAuthenticated()) {
    return { name: 'overview' }
  }
  return true
})

export default router
