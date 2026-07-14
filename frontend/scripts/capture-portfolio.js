import { chromium } from 'playwright'
import path from 'path'
import { fileURLToPath } from 'url'
import { spawnSync } from 'child_process'
import fs from 'fs'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const assetsDir = path.resolve(__dirname, '../../portfolio/assets')
fs.mkdirSync(assetsDir, { recursive: true })

const shots = [
  { name: 'painel-comercial', wait: '.kpi-row', pathAfterLogin: '/' },
  { name: 'painel-comercial-vendas', wait: '.sales-block', pathAfterLogin: '/vendas' },
]

const base = process.env.PORTFOLIO_URL || 'http://127.0.0.1:5173'
const user = process.env.DEMO_USER || 'admin'
const pass = process.env.DEMO_PASSWORD || 'demo1234'

const browser = await chromium.launch({ headless: true })
const page = await browser.newPage({
  viewport: { width: 1280, height: 900 },
  deviceScaleFactor: 2,
})

await page.goto(`${base}/login`, { waitUntil: 'networkidle' })
await page.fill('input[autocomplete="username"]', user)
await page.fill('input[autocomplete="current-password"]', pass)
await page.click('button[type="submit"]')
await page.waitForURL('**/')

for (const shot of shots) {
  const rawPath = path.join(assetsDir, `${shot.name}-raw.png`)
  const outJpg = path.join(assetsDir, `${shot.name}.jpg`)
  const outWebp = path.join(assetsDir, `${shot.name}.webp`)

  if (shot.pathAfterLogin !== '/') {
    await page.goto(`${base}${shot.pathAfterLogin}`, { waitUntil: 'networkidle' })
  }
  await page.waitForSelector(shot.wait)
  await page.waitForTimeout(900)
  await page.screenshot({ path: rawPath, type: 'png', fullPage: false })

  const py = `
from PIL import Image
raw = r${JSON.stringify(rawPath)}
jpg = r${JSON.stringify(outJpg)}
webp = r${JSON.stringify(outWebp)}
im = Image.open(raw).convert("RGB")
w, h = im.size
m = 16
crop = im.crop((m, m, w - m, h - m))
max_w = 1600
if crop.width > max_w:
    ratio = max_w / crop.width
    crop = crop.resize((max_w, int(crop.height * ratio)), Image.Resampling.LANCZOS)
crop.save(jpg, "JPEG", quality=90, optimize=True)
crop.save(webp, "WEBP", quality=86, method=6)
print(crop.size[0], crop.size[1])
`
  const r = spawnSync('python', ['-c', py], { encoding: 'utf-8' })
  if (r.status !== 0) {
    console.error(r.stderr)
    await browser.close()
    process.exit(1)
  }
  console.log('Saved', shot.name, r.stdout.trim(), '->', outJpg)
}

await browser.close()
