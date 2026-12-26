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

/** An invented photo: one flat colour on the left half, another on the right. */
function photo(left: Colour, right: Colour, width = 800, height = 600): Buffer {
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
  const row = Buffer.concat([
    Buffer.from([0]),
    ...Array.from({ length: width }, (_, x) =>
      Buffer.from(x < width / 2 ? left : right),
    ),
  ])
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk('IHDR', header),
    chunk('IDAT', deflateSync(Buffer.concat(Array(height).fill(row)))),
    chunk('IEND', Buffer.alloc(0)),
  ])
}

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
    await page.evaluate(() => [localStorage.length, sessionStorage.length]),
  ).toEqual([0, 0])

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
  await choose(page, photo([255, 250, 250], DARK))
  await confirm(page)
  await expect(page.getByText(/photo is too bright/)).toBeVisible()
  await choose(page, photo(DARK, PALE, 60, 40))
  await confirm(page)
  await expect(page.getByText(/Move closer/)).toBeVisible()

  await page.getByLabel(/photo$/).setInputFiles({
    buffer: Buffer.from('not a photo'),
    mimeType: 'image/png',
    name: 'broken.png',
  })
  await expect(page.getByRole('alert')).toContainText('could not be opened')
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
