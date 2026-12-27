import {
  type ChangeEvent,
  type KeyboardEvent,
  type MouseEvent,
  type PointerEvent,
  useEffect,
  useRef,
  useState,
} from 'react'

import {
  circlesOverlap,
  type Comparison,
  compareSoils,
  cutCircle,
  type Reason,
  type Spot,
  type Verdict,
} from './compareSoils'

/** The benchmark shrank every photo to this before scoring it. */
const LONG_SIDE = 1024
const SIZES = { small: 0.07, medium: 0.11, large: 0.16 } as const
type Size = keyof typeof SIZES
type Side = 0 | 1
const NAMES = ['A', 'B'] as const

export const ANSWERS: Record<Verdict, string> = {
  first: 'Soil A looks richer in organic carbon.',
  second: 'Soil B looks richer in organic carbon.',
  too_close: 'Too close to call.',
  retake: 'No answer from this photo.',
}

export const FIXES: Record<Reason, string> = {
  '': '',
  not_dry: 'Let both soils dry fully first. Damp soil looks darker than it is.',
  overlap: 'Move the circles apart so each one sits on its own soil.',
  too_small: 'Move closer, or make the circles bigger.',
  too_bright: 'The photo is too bright. Move both soils into even shade.',
  too_dark: 'The photo is too dark. Move both soils into even daylight.',
}

/** One photo and its own pixels, so an answer can never mix two photos. */
interface Photo {
  height: number
  pixels: ImageData
  url: string
  width: number
}

async function readPhoto(file: File): Promise<Photo> {
  const url = URL.createObjectURL(file)
  try {
    const image = new Image()
    image.src = url
    await image.decode()
    const scale = Math.min(
      1,
      LONG_SIDE / Math.max(image.naturalWidth, image.naturalHeight),
    )
    const width = Math.round(image.naturalWidth * scale)
    const height = Math.round(image.naturalHeight * scale)
    const canvas = document.createElement('canvas')
    canvas.width = width
    canvas.height = height
    const context = canvas.getContext('2d', { willReadFrequently: true })
    if (!context || !width || !height) throw new Error('unreadable photo')
    context.imageSmoothingQuality = 'high'
    context.drawImage(image, 0, 0, width, height)
    const pixels = context.getImageData(0, 0, width, height)
    return { height, pixels, url, width }
  } catch (error) {
    URL.revokeObjectURL(url)
    throw error
  }
}

const radiusOf = (photo: Photo, size: Size) =>
  Math.min(photo.width, photo.height) * SIZES[size]

const middle = (photo: Photo): [Spot, Spot] => [
  { x: photo.width * 0.27, y: photo.height / 2 },
  { x: photo.width * 0.73, y: photo.height / 2 },
]

const percent = (value: number, whole: number) =>
  `${Math.round((value / whole) * 100)}%`

export function CompareTool() {
  const frame = useRef<HTMLDivElement>(null)
  const latest = useRef(0)
  const drag = useRef<{ dx: number; dy: number; side: Side } | null>(null)
  const [photo, setPhoto] = useState<Photo | null>(null)
  const [status, setStatus] = useState<'' | 'opening' | 'failed'>('')
  const [spots, setSpots] = useState<[Spot, Spot] | null>(null)
  const [size, setSize] = useState<Size>('medium')
  const [dry, setDry] = useState(false)
  const [sameLight, setSameLight] = useState(false)
  const [result, setResult] = useState<Comparison | null>(null)
  const [moved, setMoved] = useState('')

  useEffect(
    () => () => {
      if (photo) URL.revokeObjectURL(photo.url)
    },
    [photo],
  )

  const radius = photo ? radiusOf(photo, size) : 0

  async function choose(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    // Picking the same photo again must count as a change.
    event.target.value = ''
    if (!file) return
    const turn = (latest.current += 1)
    // Everything below step 1 belongs to one photo, so it all goes before the next one opens.
    drag.current = null
    setPhoto(null)
    setSpots(null)
    setResult(null)
    setDry(false)
    setSameLight(false)
    setMoved('')
    setStatus('opening')
    try {
      const next = await readPhoto(file)
      if (turn !== latest.current) {
        URL.revokeObjectURL(next.url)
        return
      }
      setPhoto(next)
      setSpots(middle(next))
      setStatus('')
    } catch {
      if (turn === latest.current) setStatus('failed')
    }
  }

  function inside(on: Photo, spot: Spot, reach: number): Spot {
    const within = (value: number, limit: number) =>
      Math.min(limit - reach, Math.max(reach, value))
    return { x: within(spot.x, on.width), y: within(spot.y, on.height) }
  }

  function place(side: Side, to: Spot): Spot | null {
    if (!photo) return null
    const spot = inside(photo, to, radius)
    setResult(null)
    setMoved('')
    setSpots((now) =>
      now ? (side === 0 ? [spot, now[1]] : [now[0], spot]) : now,
    )
    return spot
  }

  /** Where a pointer is, in photo pixels. */
  function locate(event: { clientX: number; clientY: number }): Spot | null {
    const box = frame.current?.getBoundingClientRect()
    if (!photo || !box?.width || !box.height) return null
    return {
      x: ((event.clientX - box.left) / box.width) * photo.width,
      y: ((event.clientY - box.top) / box.height) * photo.height,
    }
  }

  /** A tap on the photo brings the nearer circle. A swipe still scrolls the page. */
  function tap(event: MouseEvent<HTMLDivElement>) {
    const at = locate(event)
    if (!at || !spots) return
    const [a, b] = spots.map((spot) => Math.hypot(spot.x - at.x, spot.y - at.y))
    place((a ?? 0) <= (b ?? 0) ? 0 : 1, at)
  }

  function grab(event: PointerEvent<HTMLButtonElement>, side: Side) {
    const at = locate(event)
    if (!at || !spots || !event.isPrimary || event.button !== 0) return
    drag.current = { dx: spots[side].x - at.x, dy: spots[side].y - at.y, side }
    event.currentTarget.setPointerCapture(event.pointerId)
  }

  function pull(event: PointerEvent<HTMLButtonElement>) {
    const at = locate(event)
    const held = drag.current
    if (at && held && event.isPrimary)
      place(held.side, { x: at.x + held.dx, y: at.y + held.dy })
  }

  function nudge(event: KeyboardEvent<HTMLButtonElement>, side: Side) {
    const moves: Record<string, [number, number]> = {
      ArrowDown: [0, 1],
      ArrowLeft: [-1, 0],
      ArrowRight: [1, 0],
      ArrowUp: [0, -1],
    }
    const move = moves[event.key]
    if (!move || !photo || !spots) return
    event.preventDefault()
    const step =
      Math.max(photo.width, photo.height) * (event.shiftKey ? 0.005 : 0.02)
    const spot = place(side, {
      x: spots[side].x + move[0] * step,
      y: spots[side].y + move[1] * step,
    })
    if (spot)
      setMoved(
        `Circle ${NAMES[side]}: ${percent(spot.x, photo.width)} across, ${percent(spot.y, photo.height)} down`,
      )
  }

  function resize(next: Size) {
    if (!photo || !spots) return
    const reach = radiusOf(photo, next)
    setResult(null)
    setMoved('')
    setSize(next)
    setSpots([inside(photo, spots[0], reach), inside(photo, spots[1], reach)])
  }

  function compare() {
    if (!photo || !spots || !dry || !sameLight) return
    if (circlesOverlap(spots[0], spots[1], radius)) {
      setResult({ lightnessGap: null, reason: 'overlap', verdict: 'retake' })
      return
    }
    setResult(
      compareSoils(
        cutCircle(photo.pixels, spots[0], radius),
        cutCircle(photo.pixels, spots[1], radius),
        dry,
      ),
    )
  }

  const ready = photo !== null && dry && sameLight

  return (
    <div className="compare-tool">
      <noscript>
        <p>This tool needs JavaScript, because it runs on your own phone.</p>
      </noscript>
      <div className="compare-step">
        <h2>1. Take one photo</h2>
        <p>
          Put two dry soils side by side in the same shade. Get close, so they
          fill the photo.
        </p>
        <label className="button button-primary compare-pick">
          {photo ? 'Use another photo' : 'Take or choose a photo'}
          <input accept="image/*" onChange={choose} type="file" />
        </label>
        <p className="compare-private">
          Your photo stays on your phone. This page does not upload or save it.
        </p>
        <div aria-live="polite">
          {status === 'opening' ? <p>Opening your photo…</p> : null}
          {status === 'failed' ? (
            <p>
              That file could not be opened as a photo. Take a new photo here,
              or try a JPEG.
            </p>
          ) : null}
        </div>
      </div>

      {photo && spots ? (
        <>
          <div className="compare-step">
            <h2>2. Put a circle on each soil</h2>
            <p>
              Tap a soil or drag a circle. Avoid stones, roots, plants and
              shadows.
            </p>
            <div className="compare-photo" onClick={tap} ref={frame}>
              <img alt="Your two soils" draggable={false} src={photo.url} />
              {([0, 1] as const).map((side) => (
                <button
                  aria-label={`Circle ${NAMES[side]}. Move it with the arrow keys.`}
                  className="compare-spot"
                  key={side}
                  onClick={(event) => event.stopPropagation()}
                  onKeyDown={(event) => nudge(event, side)}
                  onLostPointerCapture={() => (drag.current = null)}
                  onPointerDown={(event) => grab(event, side)}
                  onPointerMove={pull}
                  style={{
                    height: `${((radius * 2) / photo.height) * 100}%`,
                    left: `${(spots[side].x / photo.width) * 100}%`,
                    top: `${(spots[side].y / photo.height) * 100}%`,
                    width: `${((radius * 2) / photo.width) * 100}%`,
                  }}
                  type="button"
                >
                  <span>{NAMES[side]}</span>
                </button>
              ))}
            </div>
            <p aria-live="polite" className="compare-moved">
              {moved}
            </p>
            <fieldset className="compare-size">
              <legend>Circle size</legend>
              {(Object.keys(SIZES) as Size[]).map((name) => (
                <label key={name}>
                  <input
                    checked={size === name}
                    name="circle-size"
                    onChange={() => resize(name)}
                    type="radio"
                  />
                  {name}
                </label>
              ))}
            </fieldset>
          </div>

          <div className="compare-step">
            <h2>3. Check and compare</h2>
            <label className="compare-check">
              <input
                checked={dry}
                onChange={(event) => {
                  setDry(event.target.checked)
                  setResult(null)
                }}
                type="checkbox"
              />
              Both soils are fully dry
            </label>
            <label className="compare-check">
              <input
                checked={sameLight}
                onChange={(event) => {
                  setSameLight(event.target.checked)
                  setResult(null)
                }}
                type="checkbox"
              />
              Both are in the same light, with no shadow on either
            </label>
            <button
              className="button button-primary"
              disabled={!ready}
              onClick={compare}
              type="button"
            >
              Compare
            </button>
          </div>
        </>
      ) : null}

      <div aria-live="polite" className="compare-live">
        {result ? (
          <div className="compare-result">
            <p className="compare-answer">{ANSWERS[result.verdict]}</p>
            {result.reason ? <p>{FIXES[result.reason]}</p> : null}
            {result.verdict === 'too_close' ? (
              <p>
                Their colours are too alike to say. This is an estimate from
                colour, checked only on dried soils from Brazil. Soils
                photographed outdoors have not been checked yet.
              </p>
            ) : null}
            {result.verdict === 'first' || result.verdict === 'second' ? (
              <p>
                This is an estimate from colour and can be wrong. In our check
                on dried soils from Brazil, answers like this were right about 9
                times in 10. Soils photographed outdoors have not been checked
                yet.
              </p>
            ) : null}
          </div>
        ) : null}
      </div>
    </div>
  )
}
