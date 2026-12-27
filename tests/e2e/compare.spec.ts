import { deflateSync } from 'node:zlib'
import AxeBuilder from '@axe-core/playwright'
import { expect, type Page, test } from '@playwright/test'

type Colour = [number, number, number]

function crc(bytes: Buffer): number {
  let value = ~0
  for (const byte of bytes) {
    value ^= byte
    for (let bit = 0; bit < 8; bit += 1)
      value = (value >>> 1) ^ (value & 1 ? 0xedb88320 : 0)
  }
  return ~value >>> 0
}

/** An invented photo, painted one pixel at a time. */
function paint(
  colour: (x: number, y: number) => Colour,
  width = 800,
  height = 600,
): Buffer {
  const chunk = (name: string, body: Buffer) => {
    const named = Buffer.concat([Buffer.from(name), body])
    const size = Buffer.alloc(4)
    size.writeUInt32BE(body.length)
    const check = Buffer.alloc(4)
    check.writeUInt32BE(crc(named))
    return Buffer.concat([size, named, check])
  }
  const header = Buffer.alloc(13)
  header.writeUInt32BE(width, 0)
  header.writeUInt32BE(height, 4)
  header.set([8, 2, 0, 0, 0], 8)
  const rows = Array.from({ length: height }, (_, y) =>
    Buffer.from([
      0,
      ...Array.from({ length: width }, (_, x) => colour(x, y)).flat(),
    ]),
  )
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk('IHDR', header),
    chunk('IDAT', deflateSync(Buffer.concat(rows))),
    chunk('IEND', Buffer.alloc(0)),
  ])
}

/** One flat colour on the left half, another on the right. */
const photo = (left: Colour, right: Colour, width = 800, height = 600) =>
  paint((x) => (x < width / 2 ? left : right), width, height)

const DARK: Colour = [70, 55, 45]
const PALE: Colour = [170, 135, 100]

const answer = (page: Page) => page.locator('.compare-live')

async function choose(page: Page, buffer: Buffer) {
  await page
    .getByLabel(/photo$/)
    .setInputFiles({ buffer, mimeType: 'image/png', name: 'soils.png' })
  await expect(page.getByAltText('Your two soils')).toBeVisible()
}

async function confirm(page: Page) {
  await page.getByLabel('Both soils are fully dry').check()
  await page.getByLabel(/same light/).check()
  await page.getByRole('button', { name: 'Compare', exact: true }).click()
}

test('compares two soils without sending anything anywhere', async ({
  page,
}) => {
  await page.goto('/gsip/compare/')
  await page.waitForLoadState('networkidle')
  const sent: string[] = []
  page.on('request', (request) => {
    if (!request.url().startsWith('blob:')) sent.push(request.url())
  })
  await choose(page, photo(DARK, PALE))
  const button = page.getByRole('button', { name: 'Compare', exact: true })
  await expect(button).toBeDisabled()
  await page.getByLabel('Both soils are fully dry').check()
  await expect(button).toBeDisabled()
  await page.getByLabel(/same light/).check()
  await button.click()
  await expect(
    answer(page).getByText('Soil A looks richer in organic carbon.'),
  ).toBeVisible()
  await expect(
    answer(page).getByText(/right about 9 times in 10/),
  ).toBeVisible()
  expect(sent).toEqual([])
  expect(
    await page.evaluate(async () => [
      localStorage.length,
      sessionStorage.length,
      document.cookie.length,
      (await indexedDB.databases()).length,
      (await caches.keys()).length,
    ]),
  ).toEqual([0, 0, 0, 0, 0])

  // A new photo clears the answer and asks about dryness again.
  await choose(page, photo(PALE, DARK))
  await expect(answer(page).getByText(/looks richer/)).toHaveCount(0)
  await expect(button).toBeDisabled()
  await confirm(page)
  await expect(
    answer(page).getByText('Soil B looks richer in organic carbon.'),
  ).toBeVisible()
  expect(sent).toEqual([])
})

test('declines when it should', async ({ page }) => {
  await page.goto('/gsip/compare/')
  await choose(page, photo(DARK, DARK))
  await confirm(page)
  await expect(answer(page).getByText('Too close to call.')).toBeVisible()
  await expect(answer(page)).toContainText('checked only on dried soils')
  await expect(answer(page)).not.toContainText('9 times in 10')
  await choose(page, photo([255, 250, 250], DARK))
  await confirm(page)
  await expect(page.getByText(/photo is too bright/)).toBeVisible()
  await choose(page, photo(DARK, [5, 4, 3]))
  await confirm(page)
  await expect(answer(page).getByText(/photo is too dark/)).toBeVisible()
  await choose(page, photo(DARK, PALE, 60, 40))
  await confirm(page)
  await expect(page.getByText(/Move closer/)).toBeVisible()

  await page.getByLabel(/photo$/).setInputFiles({
    buffer: Buffer.from('not a photo'),
    mimeType: 'image/png',
    name: 'broken.png',
  })
  await expect(page.getByText(/could not be opened/)).toBeVisible()
  await expect(page.getByAltText('Your two soils')).toHaveCount(0)
})

test('circles move by touch or mouse and by keyboard', async ({ page }) => {
  await page.goto('/gsip/compare/')
  await choose(page, photo(DARK, PALE))
  await confirm(page)
  await expect(answer(page).getByText(/^Soil A looks richer/)).toBeVisible()

  // Both circles on the same colour: the nearer circle goes to the tap.
  const image = page.getByAltText('Your two soils')
  const box = (await image.boundingBox())!
  await image.click({
    force: true,
    position: { x: box.width * 0.3, y: box.height * 0.2 },
  })
  await expect(answer(page).getByText(/looks richer/)).toHaveCount(0)
  const second = page.getByRole('button', { name: /^Circle B/ })
  await second.focus()
  for (let step = 0; step < 24; step += 1)
    await page.keyboard.press('ArrowLeft')
  for (let step = 0; step < 12; step += 1)
    await page.keyboard.press('ArrowDown')
  await page.getByRole('button', { name: 'Compare', exact: true }).click()
  await expect(answer(page).getByText('Too close to call.')).toBeVisible()

  await second.focus()
  for (let step = 0; step < 24; step += 1) await page.keyboard.press('ArrowUp')
  await page.getByRole('button', { name: 'Compare', exact: true }).click()
  await expect(page.getByText(/Move the circles apart/)).toBeVisible()
})

test('stays accessible and inside a small screen with a photo open', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 640 })
  await page.goto('/gsip/compare/')
  await choose(page, photo(DARK, PALE))
  await confirm(page)
  const result = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'])
    .analyze()
  expect(result.violations.map(({ id }) => id)).toEqual([])
  expect(
    await page.evaluate(
      () =>
        document.documentElement.scrollWidth -
        document.documentElement.clientWidth,
    ),
  ).toBeLessThanOrEqual(1)
})

test('an answer never outlives the photo or the statements it rests on', async ({
  page,
}) => {
  // The first photo opens slowly, as a large one would on an old phone.
  await page.addInitScript(() => {
    const decode = HTMLImageElement.prototype.decode
    let calls = 0
    HTMLImageElement.prototype.decode = async function () {
      calls += 1
      await decode.call(this)
      if (calls === 1) await new Promise((done) => setTimeout(done, 1500))
    }
  })
  await page.goto('/gsip/compare/')
  const input = page.getByLabel(/photo$/)
  const file = (buffer: Buffer) => ({
    buffer,
    mimeType: 'image/png',
    name: 'soils.png',
  })
  await input.setInputFiles(file(photo(DARK, PALE)))
  await expect(page.getByText('Opening your photo…')).toBeVisible()
  await input.setInputFiles(file(photo(PALE, DARK)))
  await expect(page.getByAltText('Your two soils')).toBeVisible()
  await page.waitForTimeout(1800)
  await confirm(page)
  const named = answer(page).getByText('Soil B looks richer')
  await expect(named).toBeVisible()

  const dry = page.getByLabel('Both soils are fully dry')
  const light = page.getByLabel(/same light/)
  const button = page.getByRole('button', { name: 'Compare', exact: true })
  for (const change of [
    async () => {
      await dry.uncheck()
      await expect(named).toHaveCount(0)
      await dry.check()
    },
    async () => {
      await light.uncheck()
      await expect(named).toHaveCount(0)
      await light.check()
    },
    async () => {
      await page.getByLabel('large').check()
      await expect(named).toHaveCount(0)
    },
  ]) {
    await change()
    await expect(named).toHaveCount(0)
    await button.click()
    await expect(named).toBeVisible()
  }

  await input.setInputFiles(file(photo(DARK, PALE)))
  await expect(page.getByAltText('Your two soils')).toBeVisible()
  await expect(dry).not.toBeChecked()
  await expect(light).not.toBeChecked()
  await expect(named).toHaveCount(0)
})

for (const [name, centre] of [
  ['A', 216],
  ['B', 584],
] as const)
  test(`reads exactly the soil inside circle ${name}`, async ({ page }) => {
    await page.goto('/gsip/compare/')
    // A dark disc just larger than the circle, on soil as pale as the rest.
    const disc = (x: number, y: number) => Math.hypot(x - centre, y - 300) < 67
    await choose(
      page,
      paint((x, y) => (disc(x, y) ? DARK : PALE)),
    )
    await confirm(page)
    await expect(
      answer(page).getByText(`Soil ${name} looks richer`),
    ).toBeVisible()
    // The large circle takes in mostly pale soil.
    await page.getByLabel('large').check()
    await page.getByRole('button', { name: 'Compare', exact: true }).click()
    await expect(answer(page).getByText('Too close to call.')).toBeVisible()
  })

test('a slow broken file says nothing about the photo after it', async ({
  page,
}) => {
  await page.addInitScript(() => {
    const decode = HTMLImageElement.prototype.decode
    HTMLImageElement.prototype.decode = async function () {
      try {
        await decode.call(this)
      } catch (error) {
        await new Promise((done) => setTimeout(done, 1500))
        throw error
      }
    }
  })
  await page.goto('/gsip/compare/')
  await page.getByLabel(/photo$/).setInputFiles({
    buffer: Buffer.from('not a photo'),
    mimeType: 'image/png',
    name: 'broken.png',
  })
  await choose(page, photo(DARK, PALE))
  await page.waitForTimeout(1800)
  await expect(page.getByText(/could not be opened/)).toHaveCount(0)
})

test('circles follow a drag, stop on release and stay on the photo', async ({
  page,
}) => {
  await page.goto('/gsip/compare/')
  await choose(page, photo(DARK, PALE))
  const image = page.getByAltText('Your two soils')
  const circle = page.getByRole('button', { name: /^Circle A/ })
  await image.scrollIntoViewIfNeeded()
  const centre = async () => {
    const box = (await circle.boundingBox())!
    return { x: box.x + box.width / 2, y: box.y + box.height / 2 }
  }
  const start = await centre()
  await page.mouse.move(start.x + 5, start.y)
  await page.mouse.down()
  await page.mouse.move(start.x + 25, start.y - 30, { steps: 4 })
  await page.mouse.up()
  const dropped = await centre()
  expect(dropped.x - start.x).toBeCloseTo(20, 0)
  expect(dropped.y - start.y).toBeCloseTo(-30, 0)
  // Still over the circle, but no longer holding it.
  await page.mouse.move(dropped.x - 8, dropped.y + 6, { steps: 3 })
  expect(await centre()).toEqual(dropped)

  const contained = async () => {
    const [outer, inner] = [
      (await image.boundingBox())!,
      (await circle.boundingBox())!,
    ]
    expect(inner.x).toBeGreaterThanOrEqual(outer.x - 1)
    expect(inner.y).toBeGreaterThanOrEqual(outer.y - 1)
    expect(inner.x + inner.width).toBeLessThanOrEqual(outer.x + outer.width + 1)
    expect(inner.y + inner.height).toBeLessThanOrEqual(
      outer.y + outer.height + 1,
    )
  }
  await page.getByLabel('small').check()
  await circle.focus()
  for (let step = 0; step < 40; step += 1) {
    await page.keyboard.press('ArrowLeft')
    await page.keyboard.press('ArrowUp')
  }
  await contained()
  await expect(page.getByText(/^Circle A: \d+% across/)).toBeVisible()
  await page.getByLabel('large').check()
  await contained()
  // The spoken position goes once it is out of date.
  await expect(page.getByText(/^Circle A: /)).toHaveCount(0)
  await page.getByLabel('small').check()
  await circle.focus()
  for (let step = 0; step < 60; step += 1) {
    await page.keyboard.press('ArrowRight')
    await page.keyboard.press('ArrowDown')
  }
  await contained()
  await page.getByLabel('large').check()
  await contained()
})
