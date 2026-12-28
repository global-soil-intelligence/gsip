import { readFileSync } from 'node:fs'
import AxeBuilder from '@axe-core/playwright'
import { expect, test } from '@playwright/test'

const jpegFixture = readFileSync('tests/e2e/fixtures/photo.jpg')

test('public information pages have no serious accessibility violations', async ({
  page,
}) => {
  const failures: Array<{
    impact: string | null
    page: string
    rule: string
    targets: string
  }> = []
  for (const path of ['', 'card/', 'compare/', 'methods/', 'data/', 'about/']) {
    await page.goto(`/gsip/${path}`)
    const result = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'])
      .analyze()
    failures.push(
      ...result.violations
        .filter(({ impact }) => impact === 'critical' || impact === 'serious')
        .map(({ id, impact, nodes }) => ({
          impact,
          page: path || '/',
          rule: id,
          targets: nodes.flatMap(({ target }) => target).join(', '),
        })),
    )
  }
  expect(failures).toEqual([])
})

test('public information pages do not scroll sideways', async ({ page }) => {
  // WP-SITE-1J: the hero's tilted ring made the home page wider than the screen on phones
  // (11 px at 390 px) and in the narrow two-column layout (6 px at 1024 px).
  const widths = [320, 360, 390, 412, 480, 921, 1024, 1100]
  const overflow: Array<{ page: string; width: number; extra: number }> = []
  for (const width of widths) {
    await page.setViewportSize({ width, height: 844 })
    for (const path of [
      '',
      'card/',
      'compare/',
      'methods/',
      'data/',
      'about/',
    ]) {
      await page.goto(`/gsip/${path}`)
      const extra = await page.evaluate(
        () =>
          document.documentElement.scrollWidth -
          document.documentElement.clientWidth,
      )
      if (extra > 1) overflow.push({ page: path || '/', width, extra })
    }
  }
  expect(overflow).toEqual([])
})

test('public hub explains the project and connects its core paths', async ({
  page,
}) => {
  await page.goto('/gsip/')
  await expect(
    page.getByRole('heading', {
      level: 1,
      name: 'Connect phone photos to measured soil.',
    }),
  ).toBeVisible()
  await expect(
    page.getByRole('link', { name: 'Public capture closed' }).first(),
  ).toBeVisible()
  await expect(
    page.getByRole('link', { name: 'Public capture closed' }).first(),
  ).toHaveAttribute('href', './about/#launch-status')
  await page
    .getByRole('contentinfo')
    .getByRole('link', { name: 'Reference card' })
    .click()
  await expect(
    page.getByRole('heading', {
      level: 1,
      name: 'Give every phone camera a reference point.',
    }),
  ).toBeVisible()
  await expect(
    page.getByRole('link', { name: 'Download color PDF' }),
  ).toHaveAttribute(
    'href',
    '../reference-card/gsip-reference-card-v1-color.pdf',
  )
  await page
    .getByRole('navigation', { name: 'Primary navigation' })
    .getByRole('link', { name: 'Methods' })
    .click()
  await expect(
    page.getByRole('heading', {
      level: 1,
      name: 'Scientific honesty is part of the architecture.',
    }),
  ).toBeVisible()
})

test('map and capture shells are connected', async ({ page }) => {
  await page.route('https://supabase.test/rest/v1/h3_cells**', (route) =>
    route.fulfill({
      body: JSON.stringify([
        {
          h3_index: '88262b2a37fffff',
          latest_submission_date: '2026-07-23',
          n_contributors: 3,
          n_submissions: 4,
          resolution: 8,
        },
        {
          h3_index: '86262b2a7ffffff',
          latest_submission_date: '2026-07-20',
          n_contributors: 3,
          n_submissions: 3,
          resolution: 6,
        },
      ]),
      contentType: 'application/json',
      status: 200,
    }),
  )
  await page.goto('/gsip/map/')
  await expect(page.getByRole('heading')).toContainText('Read the ground')
  await expect(page.getByText(/public H3 cells loaded/i)).toBeVisible()
  await page.getByRole('button', { name: /Soil pH/i }).click()
  await expect(page.getByRole('button', { name: /Soil pH/i })).toHaveAttribute(
    'aria-pressed',
    'true',
  )
  await page.getByRole('link', { name: 'Public capture closed' }).click()
  await expect(page).toHaveURL(/\/about\/#launch-status$/)
  await page.goto('/gsip/capture/')
  await expect(page.getByRole('heading', { level: 1 })).toContainText(
    'Help map',
  )
})

test('the map page explains itself without WebGL2', async ({ page }) => {
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext
    HTMLCanvasElement.prototype.getContext = function (
      this: HTMLCanvasElement,
      type: string,
      ...rest: unknown[]
    ) {
      if (type.startsWith('webgl')) return null
      return Reflect.apply(original, this, [type, ...rest])
    } as typeof original
  })
  await page.goto('/gsip/map/')
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
  await expect(page.getByRole('alert')).toContainText('WebGL2')
})

for (const [width, height] of [
  [390, 844],
  [390, 664],
  [375, 667],
  [360, 640],
  [1024, 768],
  [1024, 600],
  [1280, 720],
  [1366, 640],
  [1280, 800],
]) {
  test(`the map panels do not overlap at ${width}x${height}`, async ({
    page,
  }) => {
    // A key as tall as the real one, so an unbounded legend would be caught.
    await page.route('https://maps.isric.org/**', (route) =>
      route.fulfill({
        body: '<svg xmlns="http://www.w3.org/2000/svg" width="66" height="500"/>',
        contentType: 'image/svg+xml',
        status: 200,
      }),
    )
    await page.setViewportSize({ height, width })
    await page.goto('/gsip/map/')
    const gap = async () => {
      const intro = await page.locator('.map-intro').boundingBox()
      const panel = await page.locator('.layer-panel').boundingBox()
      if (!intro || !panel) throw new Error('A map panel is missing')
      return panel.y - (intro.y + intro.height)
    }
    expect(await gap()).toBeGreaterThanOrEqual(0)
    await page.getByText('Show colour key').click()
    await expect(page.locator('.legend-scroll')).toBeVisible()
    expect(await gap()).toBeGreaterThanOrEqual(0)
    // Playwright refuses a click that another element would receive.
    await page.getByRole('button', { name: 'Zoom in' }).click({ trial: true })
    await page.getByRole('button', { name: 'Zoom out' }).click({ trial: true })
  })
}

test('airplane-mode capture persists then syncs through the hosted path', async ({
  page,
  context,
  browserName,
}) => {
  const requestOrder: string[] = []
  await context.route('https://supabase.test/**', async (route) => {
    const request = route.request()
    const url = new URL(request.url())
    const method = request.method()
    requestOrder.push(`${method} ${url.pathname}`)
    const json = (body: unknown, status = 200) =>
      route.fulfill({
        body: JSON.stringify(body),
        contentType: 'application/json',
        status,
      })

    if (url.pathname === '/auth/v1/signup') {
      const timestamp = '2026-07-23T00:00:00Z'
      return json({
        access_token: 'e2e-access-token',
        expires_in: 3600,
        refresh_token: 'e2e-refresh-token',
        token_type: 'bearer',
        user: {
          app_metadata: { provider: 'anonymous', providers: ['anonymous'] },
          aud: 'authenticated',
          created_at: timestamp,
          id: '30000000-0000-4000-8000-000000000099',
          identities: [],
          is_anonymous: true,
          role: 'authenticated',
          updated_at: timestamp,
          user_metadata: {},
        },
      })
    }
    if (url.pathname === '/rest/v1/contributors' && method === 'GET')
      return json([])
    if (url.pathname === '/rest/v1/contributors' && method === 'POST') {
      return json({ id: '20000000-0000-4000-8000-000000000099' }, 201)
    }
    if (url.pathname.startsWith('/rest/v1/') && method === 'GET')
      return json([])
    if (url.pathname.startsWith('/rest/v1/') && method === 'POST') {
      return route.fulfill({ body: '', status: 201 })
    }
    if (url.pathname.startsWith('/storage/v1/object/incoming-photos/')) {
      return json({ Key: url.pathname }, 200)
    }
    if (url.pathname === '/functions/v1/prior-attach') return json({})
    return route.abort('failed')
  })
  await page.goto('/gsip/capture/')
  if (browserName !== 'webkit') {
    await page.evaluate(() => navigator.serviceWorker.ready)
    await page.reload()
    await page.waitForFunction(() =>
      Boolean(navigator.serviceWorker.controller),
    )
  }
  for (const name of ['shot-a', 'shot-b']) {
    await page.locator(`[name="${name}"]`).setInputFiles({
      buffer: jpegFixture,
      mimeType: 'image/jpeg',
      name: `${name}.jpg`,
    })
    // Keep a browser-memory copy. Playwright WebKit's temporary upload file
    // becomes unreadable when its network context enters offline mode.
    await page.locator(`[name="${name}"]`).evaluate(async (input) => {
      const source = (input as HTMLInputElement).files?.[0]
      if (!source) throw new Error('JPEG fixture was not attached')
      const transfer = new DataTransfer()
      transfer.items.add(
        new File([await source.arrayBuffer()], source.name, {
          lastModified: source.lastModified,
          type: source.type,
        }),
      )
      ;(input as HTMLInputElement).files = transfer.files
    })
  }
  await page.getByLabel('Land cover').selectOption('cropland')
  await page.getByLabel('Surface condition').selectOption('moist')
  await page.getByLabel('Latitude').fill('41.9483')
  await page.getByLabel('Longitude').fill('-93.625')
  await page.getByRole('checkbox', { name: /sampling rules/i }).check()
  await page.getByRole('checkbox', { name: /I own these photos/i }).check()
  if (browserName === 'webkit') {
    // WebKit's Playwright transport cannot read a temporary camera file after
    // context.setOffline(true). Its browser project blocks service workers so
    // cross-origin hosted-path mocks remain observable.
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'onLine', {
        configurable: true,
        value: false,
      })
    })
  } else {
    await context.setOffline(true)
  }
  await page.getByRole('button', { name: /queue observation/i }).click()
  await expect(page.getByText(/saved offline/i)).toBeVisible()
  await expect(page.getByText('1 queued')).toBeVisible()
  if (browserName !== 'webkit') {
    await page.reload()
    await expect(page.getByText('1 queued')).toBeVisible()
    await context.setOffline(false)
  } else {
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'onLine', {
        configurable: true,
        value: true,
      })
      window.dispatchEvent(new Event('online'))
    })
  }
  await expect
    .poll(() => requestOrder)
    .toEqual(
      expect.arrayContaining([
        'POST /auth/v1/signup',
        'POST /rest/v1/contribution_grants',
        'POST /rest/v1/submissions',
        'POST /rest/v1/rpc/finalize_submission',
      ]),
    )
  await expect(page.getByText(/1 observation synced/i)).toBeVisible()
  await expect(page.getByText('1 queued')).not.toBeVisible()
})
