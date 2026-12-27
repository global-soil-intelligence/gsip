/**
 * Which of two dry soils in one photo looks richer in organic carbon (WP-SITE-1M, SPEC §19).
 *
 * The same rule as pipeline/compare_soils.py, which is what the published benchmark scored. Both
 * answer tests/fixtures/compare-soils.json, so neither can change alone.
 */
export const MIN_LIGHTNESS_GAP = 10
export const MIN_PIXELS = 400
export const MAX_BLOWN_SHARE = 0.05
export const BLOWN_LEVEL = 250
export const MIN_MEDIAN_LEVEL = 12

export type Verdict = 'first' | 'second' | 'too_close' | 'retake'
export type Reason =
  '' | 'not_dry' | 'overlap' | 'too_small' | 'too_bright' | 'too_dark'

export interface Comparison {
  verdict: Verdict
  reason: Reason
  /** First minus second, CIE L*. Null when the photo was refused. */
  lightnessGap: number | null
}

/** Red, green, blue, 0 to 255, one after another. */
export type Pixels = Uint8Array | Uint8ClampedArray

function median(counts: Uint32Array, total: number): number {
  const lower = Math.floor((total - 1) / 2)
  const upper = Math.floor(total / 2)
  let seen = 0
  let first = -1
  for (let level = 0; level < 256; level += 1) {
    seen += counts[level] ?? 0
    if (first < 0 && seen > lower) first = level
    if (seen > upper) return (first + level) / 2
  }
  return 0
}

function lightness(red: number, green: number, blue: number): number {
  const linear = (value: number) => {
    const share = value / 255
    return share <= 0.04045 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4
  }
  const y =
    0.2126729 * linear(red) +
    0.7151522 * linear(green) +
    0.072175 * linear(blue)
  const f = y > 216 / 24389 ? Math.cbrt(y) : ((24389 / 27) * y + 16) / 116
  return 116 * f - 16
}

function read(pixels: Pixels): { light: number; problem: Reason } {
  const total = Math.floor(pixels.length / 3)
  if (total < MIN_PIXELS) return { light: 0, problem: 'too_small' }
  const channels = [0, 1, 2].map(() => new Uint32Array(256))
  const brightest = new Uint32Array(256)
  let blown = 0
  for (let at = 0; at < total * 3; at += 3) {
    let top = 0
    for (let channel = 0; channel < 3; channel += 1) {
      const level = pixels[at + channel] ?? 0
      const counts = channels[channel]
      if (counts) counts[level] = (counts[level] ?? 0) + 1
      if (level > top) top = level
    }
    brightest[top] = (brightest[top] ?? 0) + 1
    if (top >= BLOWN_LEVEL) blown += 1
  }
  if (blown / total > MAX_BLOWN_SHARE)
    return { light: 0, problem: 'too_bright' }
  if (median(brightest, total) < MIN_MEDIAN_LEVEL)
    return { light: 0, problem: 'too_dark' }
  const [red = 0, green = 0, blue = 0] = channels.map((counts) =>
    median(counts, total),
  )
  return { light: lightness(red, green, blue), problem: '' }
}

/** `bothDry` is the person's own answer: a photo cannot show it. */
export function compareSoils(
  first: Pixels,
  second: Pixels,
  bothDry: boolean,
): Comparison {
  const refuse = (reason: Reason): Comparison => ({
    verdict: 'retake',
    reason,
    lightnessGap: null,
  })
  if (bothDry !== true) return refuse('not_dry')
  const one = read(first)
  if (one.problem) return refuse(one.problem)
  const two = read(second)
  if (two.problem) return refuse(two.problem)
  const lightnessGap = one.light - two.light
  if (Math.abs(lightnessGap) < MIN_LIGHTNESS_GAP)
    return { verdict: 'too_close', reason: '', lightnessGap }
  return {
    verdict: lightnessGap < 0 ? 'first' : 'second',
    reason: '',
    lightnessGap,
  }
}

export interface Spot {
  /** Centre, in photo pixels. */
  x: number
  y: number
}

/** The pixels inside one circle of an RGBA photo. */
export function cutCircle(
  photo: { data: Uint8ClampedArray; height: number; width: number },
  spot: Spot,
  radius: number,
): Uint8Array {
  const kept: number[] = []
  const top = Math.max(0, Math.ceil(spot.y - radius))
  const bottom = Math.min(photo.height - 1, Math.floor(spot.y + radius))
  const left = Math.max(0, Math.ceil(spot.x - radius))
  const right = Math.min(photo.width - 1, Math.floor(spot.x + radius))
  for (let y = top; y <= bottom; y += 1)
    for (let x = left; x <= right; x += 1) {
      if ((x - spot.x) ** 2 + (y - spot.y) ** 2 > radius ** 2) continue
      const at = (y * photo.width + x) * 4
      kept.push(
        photo.data[at] ?? 0,
        photo.data[at + 1] ?? 0,
        photo.data[at + 2] ?? 0,
      )
    }
  return Uint8Array.from(kept)
}

export function circlesOverlap(
  first: Spot,
  second: Spot,
  radius: number,
): boolean {
  return Math.hypot(first.x - second.x, first.y - second.y) < 2 * radius
}
