import { useEffect, useRef, useState } from 'react'
import * as maplibregl from 'maplibre-gl'
import mapWorkerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import type { Map as MapLibreMap, MapLayerMouseEvent } from 'maplibre-gl'
import { Protocol } from 'pmtiles'
import { legendGradient, legendLabels } from '@gsip/schema'
import {
  cellSummary,
  contributionFeatures,
  loadContributionCells,
  PRIOR_LAYERS,
  priorSource,
  priorTilesBase,
  type PriorLayer,
  type PriorLayerId,
  wmsLegendNote,
  wmsLegendUrl,
} from './mapData'
import 'maplibre-gl/dist/maplibre-gl.css'

// MapLibre's dynamic sibling URL is invisible to Vite; bundle the complete worker.
maplibregl.setWorkerUrl(mapWorkerUrl)

let protocolRegistered = false
const captureLive = import.meta.env.VITE_CAPTURE_LIVE === 'true'

export function Legend({ layer }: { layer: PriorLayer }) {
  const [legendFailed, setLegendFailed] = useState(false)
  if (!priorTilesBase()) {
    return (
      <div
        className="legend legend-wms"
        aria-label={`${layer.label} legend from ISRIC`}
      >
        {legendFailed ? (
          <span>Colours follow ISRIC&rsquo;s SoilGrids map service.</span>
        ) : (
          // ISRIC's key is a tall image, so it stays folded until asked for.
          <details>
            <summary>Show colour key</summary>
            <p>{wmsLegendNote(layer)}</p>
            <div
              aria-label={`${layer.label} colour key, scrollable`}
              className="legend-scroll"
              role="region"
              tabIndex={0}
            >
              <img
                alt={`ISRIC legend for ${layer.label}`}
                onError={() => setLegendFailed(true)}
                src={wmsLegendUrl(layer)}
              />
            </div>
          </details>
        )}
      </div>
    )
  }
  const labels = legendLabels(layer.palette)
  return (
    <div className="legend" aria-label={`${layer.label} legend`}>
      <span>{labels.low}</span>
      <i
        data-testid={`legend-gradient-${layer.id}`}
        style={{ background: legendGradient(layer.palette) }}
      />
      <span>{labels.high}</span>
    </div>
  )
}

function registerPmtiles() {
  if (protocolRegistered) return
  const protocol = new Protocol()
  maplibregl.addProtocol('pmtiles', protocol.tile)
  protocolRegistered = true
}

export function App() {
  const container = useRef<HTMLDivElement>(null)
  const mapRef = useRef<MapLibreMap | null>(null)
  const [activeLayer, setActiveLayer] = useState<PriorLayerId>('soc')
  const [mapStatus, setMapStatus] = useState('Loading public soil layers…')
  const [mapFailed, setMapFailed] = useState(false)

  useEffect(() => {
    if (!container.current) return
    let map: MapLibreMap
    try {
      registerPmtiles()
      map = new maplibregl.Map({
        attributionControl: false,
        center: [8, 12],
        container: container.current,
        maxZoom: 12,
        minZoom: 1,
        style: {
          layers: [
            {
              id: 'background',
              paint: { 'background-color': '#132822' },
              type: 'background',
            },
          ],
          sources: {},
          version: 8,
        },
        zoom: 1.7,
      })
    } catch (error) {
      // MapLibre throws when WebGL2 is missing. Uncaught here, that would unmount the page.
      console.warn('The map could not start', error)
      setMapFailed(true)
      return
    }
    mapRef.current = map
    map.addControl(
      new maplibregl.NavigationControl({ showCompass: false }),
      'bottom-right',
    )
    map.addControl(
      new maplibregl.AttributionControl({
        compact: true,
        customAttribution:
          'SoilGrids © ISRIC, CC BY 4.0 · Contributions are k-anonymous H3 cells',
      }),
      'bottom-right',
    )
    map.on('load', () => {
      for (const layer of PRIOR_LAYERS) {
        map.addSource(`prior-${layer.id}`, priorSource(layer))
        map.addLayer({
          id: `prior-${layer.id}`,
          layout: { visibility: layer.id === 'soc' ? 'visible' : 'none' },
          maxzoom: 13,
          paint: { 'raster-opacity': 0.78, 'raster-resampling': 'linear' },
          source: `prior-${layer.id}`,
          type: 'raster',
        })
      }
      map.addSource('contributions', {
        data: contributionFeatures([]),
        type: 'geojson',
      })
      map.addLayer({
        id: 'contribution-density',
        paint: {
          'fill-color': [
            'interpolate',
            ['linear'],
            ['get', 'count'],
            1,
            '#f7d873',
            5,
            '#ed8b42',
            20,
            '#cf4d3f',
          ],
          'fill-opacity': [
            'match',
            ['get', 'resolution'],
            4,
            0.35,
            6,
            0.55,
            0.78,
          ],
          'fill-outline-color': '#fff4c2',
        },
        source: 'contributions',
        type: 'fill',
      })
      map.on('click', 'contribution-density', (event: MapLayerMouseEvent) => {
        // Rendered features come topmost first: the finest cell under the pointer.
        const feature = event.features?.[0]
        if (!feature) return
        const lines = cellSummary({
          contributors: Number(feature.properties?.contributors ?? 0),
          count: Number(feature.properties?.count ?? 0),
          h3: String(feature.properties?.h3 ?? ''),
          latest: String(feature.properties?.latest ?? 'Unknown'),
          resolution: Number(feature.properties?.resolution ?? 0),
        })
        // Text nodes only: aggregate values never become markup.
        const content = document.createElement('div')
        const heading = document.createElement('strong')
        heading.textContent = lines[0]
        content.append(heading)
        for (const line of lines.slice(1)) {
          content.append(document.createElement('br'), line)
        }
        new maplibregl.Popup({ closeButton: false })
          .setLngLat(event.lngLat)
          .setDOMContent(content)
          .addTo(map)
      })
      map.on('mouseenter', 'contribution-density', () => {
        map.getCanvas().style.cursor = 'pointer'
      })
      map.on('mouseleave', 'contribution-density', () => {
        map.getCanvas().style.cursor = ''
      })
      void loadContributionCells()
        .then((cells) => {
          const source = map.getSource(
            'contributions',
          ) as maplibregl.GeoJSONSource
          source.setData(contributionFeatures(cells))
          setMapStatus(
            cells.length
              ? `${cells.length} public H3 cells loaded. Each holds at least three contributors; no precise points are shown.`
              : 'No QA-passed public contributions yet.',
          )
        })
        .catch(() => {
          setMapStatus(
            'Contribution layer unavailable. No placeholder data is shown.',
          )
        })
    })
    return () => {
      map.remove()
      mapRef.current = null
    }
  }, [])

  function chooseLayer(id: PriorLayerId) {
    setActiveLayer(id)
    const map = mapRef.current
    if (!map?.isStyleLoaded()) return
    for (const layer of PRIOR_LAYERS)
      map.setLayoutProperty(
        `prior-${layer.id}`,
        'visibility',
        layer.id === id ? 'visible' : 'none',
      )
  }

  const selected = PRIOR_LAYERS.find((layer) => layer.id === activeLayer)!
  return (
    <main className="map-shell">
      <div
        ref={container}
        className="map-canvas"
        aria-label="Interactive global soil map"
      />
      <header className="map-header">
        <a
          className="brand"
          href="../"
          aria-label="Global Soil Intelligence home"
        >
          <span className="brand-mark">G</span>
          <span>Global Soil Intelligence</span>
        </a>
        <a
          className="contribute"
          href={captureLive ? '../capture/' : '../about/#launch-status'}
        >
          {captureLive ? 'Contribute an observation' : 'Public capture closed'}
        </a>
      </header>

      <div className="map-side">
        <section className="map-intro" aria-labelledby="map-title">
          <p className="eyebrow">Open soil context</p>
          <h1 id="map-title">Read the ground globally.</h1>
          <p>
            Explore SoilGrids priors alongside privacy-preserving community
            coverage. Zooming past level 8 overzooms the same native soil
            tiles—no false precision is introduced.
          </p>
        </section>

        {mapFailed ? (
          <section
            className="layer-panel map-unavailable"
            aria-labelledby="map-unavailable-title"
            role="alert"
          >
            <h2 id="map-unavailable-title">The map can’t be drawn here.</h2>
            <p>
              It needs WebGL2 graphics, which most likely this browser or device
              has turned off or doesn’t support. Try an up-to-date browser, or
              turn on hardware acceleration.
            </p>
            <p>
              <a href="../methods/">How the soil layers are used</a>
              <a href="../data/">Open data plan</a>
              <a href="https://soilgrids.org/">SoilGrids at ISRIC</a>
            </p>
          </section>
        ) : (
          <section className="layer-panel" aria-label="Map layers">
            <p className="panel-label">Soil property</p>
            <div className="layer-buttons">
              {PRIOR_LAYERS.map((layer) => (
                <button
                  aria-pressed={activeLayer === layer.id}
                  key={layer.id}
                  onClick={() => chooseLayer(layer.id)}
                  type="button"
                >
                  <span>{layer.label}</span>
                  <small>{layer.unit}</small>
                </button>
              ))}
            </div>
            <Legend key={selected.id} layer={selected} />
            <p className="map-status" aria-live="polite">
              {mapStatus}
            </p>
          </section>
        )}
      </div>
    </main>
  )
}
