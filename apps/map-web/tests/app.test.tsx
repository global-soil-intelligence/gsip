import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { SupabaseClient } from '@supabase/supabase-js'
import type { Database } from '@gsip/schema'
import {
  cellSummary,
  contributionFeatures,
  fetchContributionCells,
  PRIOR_LAYERS,
  priorSource,
  wmsLegendNote,
} from '../src/mapData'

const workerConfig = vi.hoisted(() => ({
  constructMap: vi.fn(),
  setWorkerUrl: vi.fn(),
}))

vi.mock('maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url', () => ({
  default: '/synthetic-map-worker.js',
}))

vi.mock('maplibre-gl', () => ({
  setWorkerUrl: workerConfig.setWorkerUrl,
  addProtocol: vi.fn(),
  AttributionControl: class {},
  Map: class {
    constructor() {
      workerConfig.constructMap()
    }
    addControl() {}
    on() {}
    remove() {}
  },
  NavigationControl: class {},
}))

vi.mock('pmtiles', () => ({
  Protocol: class {
    tile = vi.fn()
  },
}))

import { App, Legend } from '../src/App'
import { legendGradient, paletteLayer, SOILGRIDS_PALETTE } from '@gsip/schema'

afterEach(() => {
  cleanup()
  vi.unstubAllEnvs()
})

function rgb(hex: string): string {
  const value = Number.parseInt(hex.slice(1), 16)
  return `rgb(${(value >> 16) & 255}, ${(value >> 8) & 255}, ${value & 255})`
}

describe('prior legends', () => {
  it('takes every layer palette from the versioned JSON the tile builder reads', () => {
    expect(PRIOR_LAYERS.map((layer) => layer.id)).toEqual(['soc', 'ph', 'clay'])
    for (const layer of PRIOR_LAYERS) {
      // The same object, not a copy: the map cannot carry its own colours.
      expect(layer.palette).toBe(paletteLayer(layer.id))
      expect(SOILGRIDS_PALETTE.layers).toContain(layer.palette)
      expect(layer.unit).toBe(layer.palette.unit)
    }
  })

  it('loads only archives built with the palette its legends are drawn from', () => {
    vi.stubEnv('VITE_PRIOR_TILES_BASE', 'https://tiles.example/gsip/')
    expect(PRIOR_LAYERS.map((layer) => priorSource(layer))).toEqual(
      PRIOR_LAYERS.map((layer) =>
        expect.objectContaining({
          maxzoom: 8,
          url: `pmtiles://https://tiles.example/gsip/${SOILGRIDS_PALETTE.version}/${layer.id}.pmtiles`,
        }),
      ),
    )
  })

  it('renders each legend with the palette stop colours in order', () => {
    vi.stubEnv('VITE_PRIOR_TILES_BASE', 'https://tiles.example/gsip/')
    for (const layer of PRIOR_LAYERS) {
      render(<Legend layer={layer} />)
      const drawn = screen.getByTestId(`legend-gradient-${layer.id}`).style
        .background
      const positions = paletteLayer(layer.id).stops.map((stop) =>
        Math.max(drawn.indexOf(rgb(stop.color)), drawn.indexOf(stop.color)),
      )
      expect(positions.every((position) => position >= 0)).toBe(true)
      expect([...positions].sort((a, b) => a - b)).toEqual(positions)
      cleanup()
    }
  })

  it('draws every PMTiles legend from the palette that colours the tiles', () => {
    vi.stubEnv('VITE_PRIOR_TILES_BASE', 'https://tiles.example/gsip/')
    for (const layer of PRIOR_LAYERS) {
      render(<Legend layer={layer} />)
      const gradient = screen.getByTestId(`legend-gradient-${layer.id}`)
      // jsdom normalizes colours, so compare against the same normalization.
      const probe = document.createElement('i')
      probe.style.background = legendGradient(layer.palette)
      expect(gradient.style.background).toBe(probe.style.background)
      expect(gradient.style.background).not.toBe('')
      cleanup()
    }
  })

  it('shows ISRIC’s own legend for the WMS fallback it does not colour', () => {
    const soc = PRIOR_LAYERS[0]
    render(<Legend layer={soc} />)
    const image = screen.getByRole('img', {
      name: /ISRIC legend for Organic carbon/i,
      hidden: true,
    })
    expect(image.getAttribute('src')).toContain('request=GetLegendGraphic')
    expect(image.getAttribute('src')).toContain('layer=soc_0-5cm_mean')
  })

  it('states the units ISRIC’s key is really printed in', () => {
    const notes = PRIOR_LAYERS.map((layer) => wmsLegendNote(layer))
    expect(notes).toEqual([
      'Values in this key are 10 times the g/kg value. Divide by 10 to read g/kg.',
      'Values in this key are 10 times the pH value. Divide by 10 to read pH.',
      'Values in this key are in g/kg.',
    ])
    for (const [index, layer] of PRIOR_LAYERS.entries()) {
      render(<Legend layer={layer} />)
      expect(screen.getByText(notes[index])).toBeDefined()
      cleanup()
    }
  })

  it('keeps ISRIC’s tall key folded until it is asked for', () => {
    const { container } = render(<Legend layer={PRIOR_LAYERS[0]} />)
    expect(container.querySelector('details')?.open).toBe(false)
  })
})

describe('public map', () => {
  it('configures the bundled worker before constructing a map', () => {
    render(<App />)
    expect(workerConfig.setWorkerUrl).toHaveBeenCalledWith(
      '/synthetic-map-worker.js',
    )
    expect(workerConfig.setWorkerUrl.mock.invocationCallOrder[0]).toBeLessThan(
      workerConfig.constructMap.mock.invocationCallOrder[0],
    )
  })

  it('explains itself instead of going blank when the map cannot start', () => {
    workerConfig.constructMap.mockImplementationOnce(() => {
      throw new Error('WebGL2 is required to display this map.')
    })
    render(<App />)
    expect(
      screen.getByRole('heading', { name: 'Read the ground globally.' }),
    ).toBeDefined()
    expect(screen.getByRole('alert').textContent).toContain('WebGL2')
    expect(screen.queryByRole('region', { name: 'Map layers' })).toBeNull()
  })

  it('does not invite contributions while public capture is closed', () => {
    render(<App />)
    expect(screen.queryByRole('link', { name: /contribute/i })).toBeNull()
    expect(
      screen
        .getByRole('link', { name: 'Public capture closed' })
        .getAttribute('href'),
    ).toBe('../about/#launch-status')
  })

  it('offers all Phase 1 layers and units', () => {
    render(<App />)
    for (const layer of PRIOR_LAYERS) {
      expect(
        screen.getByRole('button', { name: new RegExp(layer.label, 'i') }),
      ).toBeDefined()
      expect(screen.getAllByText(layer.unit).length).toBeGreaterThan(0)
    }
  })

  it('renders contribution cells as H3 polygons with no point coordinates', () => {
    const collection = contributionFeatures([
      {
        contributors: 3,
        count: 3,
        h3: '88262b2a37fffff',
        latest: '2026-06-01',
        resolution: 8,
      },
    ])
    expect(collection.features[0].geometry.type).toBe('Polygon')
    expect(collection.features[0].properties).toEqual(
      expect.objectContaining({
        count: 3,
        latest: '2026-06-01',
        resolution: 8,
      }),
    )
  })

  it('draws k-anonymous cells of all three resolutions, coarse first', () => {
    const collection = contributionFeatures([
      {
        contributors: 3,
        count: 5,
        h3: '88262b2a37fffff',
        latest: '2026-06-01',
        resolution: 8,
      },
      {
        contributors: 4,
        count: 4,
        h3: '84262b3ffffffff',
        latest: '2026-05-01',
        resolution: 4,
      },
      {
        contributors: 3,
        count: 3,
        h3: '86262b287ffffff',
        latest: '2026-05-21',
        resolution: 6,
      },
    ])
    expect(
      collection.features.map((feature) => feature.properties.resolution),
    ).toEqual([4, 6, 8])
    for (const feature of collection.features)
      expect(feature.geometry.coordinates[0].length).toBeGreaterThanOrEqual(7)
  })

  it('summarizes a cell with its resolution and contributors, never a point', () => {
    expect(
      cellSummary({
        contributors: 3,
        count: 4,
        h3: '86262b287ffffff',
        latest: '2026-05-21',
        resolution: 6,
      }),
    ).toEqual([
      '4 contributions from 3 contributors',
      'Resolution 6 cell, about 36 km²',
      'Latest: 2026-05-21',
    ])
  })

  it('pages through every public H3 aggregate beyond the REST row cap', async () => {
    const rows = Array.from({ length: 1001 }, (_, index) => ({
      h3_index: `88${index.toString(16).padStart(13, '0')}`,
      latest_submission_date: '2026-07-23',
      n_contributors: 3,
      n_submissions: index + 3,
      resolution: 8,
    }))
    const ranges: Array<[number, number]> = []
    const query = {
      gt: vi.fn(),
      order: vi.fn(),
      range: vi.fn((start: number, end: number) => {
        ranges.push([start, end])
        return Promise.resolve({
          data: rows.slice(start, end + 1),
          error: null,
        })
      }),
      select: vi.fn(),
    }
    query.select.mockReturnValue(query)
    query.gt.mockReturnValue(query)
    query.order.mockReturnValue(query)
    const client = {
      from: vi.fn(() => query),
    } as unknown as SupabaseClient<Database>

    const cells = await fetchContributionCells(client)

    expect(cells).toHaveLength(1001)
    expect(ranges).toEqual([
      [0, 999],
      [1000, 1999],
    ])
    expect(cells.at(-1)).toEqual({
      contributors: 3,
      count: 1003,
      h3: rows.at(-1)?.h3_index,
      latest: '2026-07-23',
      resolution: 8,
    })
    expect(query.select).toHaveBeenCalledWith(
      'h3_index,resolution,n_submissions,n_contributors,latest_submission_date',
    )
  })
})
