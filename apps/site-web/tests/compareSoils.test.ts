import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'vitest'

import {
  circlesOverlap,
  compareSoils,
  cutCircle,
  MIN_LIGHTNESS_GAP,
} from '../src/compareSoils'

type Run = [number, number, number, number]
interface Case {
  both_dry: boolean
  first: Run[]
  lightness_gap: number | null
  name: string
  reason: string
  second: Run[]
  verdict: string
}

// Joined at run time so the bundler does not treat it as an asset.
const fixture = ['..', '..', '..', 'tests', 'fixtures', 'compare-soils.json']
const shared = JSON.parse(
  readFileSync(
    fileURLToPath(new URL(fixture.join('/'), import.meta.url)),
    'utf8',
  ),
) as { cases: Case[] }

const pixels = (runs: Run[]) =>
  Uint8Array.from(
    runs.flatMap(([red, green, blue, count]) =>
      Array.from({ length: count }, () => [red, green, blue]).flat(),
    ),
  )

describe('the same rule as the benchmarked Python code', () => {
  it.each(shared.cases.map((entry) => [entry.name, entry] as const))(
    '%s',
    (_, entry) => {
      const result = compareSoils(
        pixels(entry.first),
        pixels(entry.second),
        entry.both_dry,
      )
      expect([result.verdict, result.reason]).toEqual([
        entry.verdict,
        entry.reason,
      ])
      if (entry.lightness_gap === null) expect(result.lightnessGap).toBeNull()
      else expect(result.lightnessGap).toBeCloseTo(entry.lightness_gap, 6)
    },
  )

  it('covers every answer and keeps the tested cut-off', () => {
    expect(
      new Set(shared.cases.map(({ reason, verdict }) => verdict + reason)).size,
    ).toBe(7)
    expect(MIN_LIGHTNESS_GAP).toBe(10)
  })
})

describe('cutting a circle from a photo', () => {
  it('keeps only pixels inside it, in RGB order', () => {
    const width = 20
    const data = new Uint8ClampedArray(width * 10 * 4)
    for (let y = 0; y < 10; y += 1)
      for (let x = 0; x < width; x += 1)
        data.set([x, y, 7, 255], (y * width + x) * 4)
    const cut = cutCircle({ data, height: 10, width }, { x: 12, y: 5 }, 2)
    expect(cut).toHaveLength(13 * 3)
    for (let at = 0; at < cut.length; at += 3) {
      const [x = 0, y = 0, blue] = cut.slice(at, at + 3)
      expect(Math.hypot(x - 12, y - 5)).toBeLessThanOrEqual(2)
      expect(blue).toBe(7)
    }
  })

  it('stays inside the photo at its edge', () => {
    const data = new Uint8ClampedArray(10 * 10 * 4).fill(9)
    expect(
      cutCircle({ data, height: 10, width: 10 }, { x: 0, y: 0 }, 2),
    ).toHaveLength(6 * 3)
  })

  it('knows when two circles share soil', () => {
    expect(circlesOverlap({ x: 0, y: 0 }, { x: 9, y: 0 }, 5)).toBe(true)
    expect(circlesOverlap({ x: 0, y: 0 }, { x: 10, y: 0 }, 5)).toBe(false)
  })
})
