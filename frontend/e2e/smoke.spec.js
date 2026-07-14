import { test, expect } from '@playwright/test'

const user = process.env.DEMO_USER || 'admin'
const pass = process.env.DEMO_PASSWORD || 'demo1234'

test('login, overview KPIs and create sale flow', async ({ page }) => {
  await page.goto('/login')
  await page.getByLabel('Usuário').fill(user)
  await page.getByLabel('Senha').fill(pass)
  await page.getByRole('button', { name: 'Entrar' }).click()
  await expect(page).toHaveURL(/\/$|\/\?/)
  await expect(page.getByRole('heading', { name: 'Visão geral' })).toBeVisible()
  await expect(page.locator('.kpi-row')).toBeVisible()

  await page.getByRole('link', { name: 'Vendas' }).first().click()
  await expect(page.getByRole('heading', { name: 'Vendas', exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Nova venda' }).click()
  await page.getByLabel('Cliente').fill(`Cliente E2E ${Date.now()}`)
  await page.getByLabel('Valor (R$)').fill('199.9')
  await page.getByRole('button', { name: 'Salvar' }).click()
  await expect(page.getByText('Venda registrada')).toBeVisible({ timeout: 10_000 })
})
