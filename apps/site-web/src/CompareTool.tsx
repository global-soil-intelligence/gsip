import {
  type ChangeEvent,
  type KeyboardEvent,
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

interface Photo {
  height: number
  url: string
  width: number
}

async function readPhoto(file: File, canvas: HTMLCanvasElement) {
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
    const context = canvas.getContext('2d', { willReadFrequently: true })
    if (!context || !width || !height) throw new Error('unreadable photo')
    canvas.width = width
    canvas.height = height
    context.imageSmoothingQuality = 'high'
    context.drawImage(image, 0, 0, width, height)
    return { height, url, width }
  } catch (error) {
    URL.revokeObjectURL(url)
    throw error
  }
}

const middle = (photo: Photo): [Spot, Spot] => [
  { x: photo.width * 0.27, y: photo.height / 2 },
  { x: photo.width * 0.73, y: photo.height / 2 },
]

export function CompareTool() {
  const canvas = useRef<HTMLCanvasElement>(null)
  const latest = useRef(0)
  const dragging = useRef<Side | null>(null)
  const [photo, setPhoto] = useState<Photo | null>(null)
  const [failed, setFailed] = useState(false)
  const [spots, setSpots] = useState<[Spot, Spot] | null>(null)
  const [size, setSize] = useState<Size>('medium')
  const [dry, setDry] = useState(false)
  const [sameLight, setSameLight] = useState(false)
  const [result, setResult] = useState<Comparison | null>(null)

  useEffect(
    () => () => {
      if (photo) URL.revokeObjectURL(photo.url)
    },
    [photo],
  )

  const radius = photo ? Math.min(photo.width, photo.height) * SIZES[size] : 0

  async function choose(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    // Picking the same photo again must count as a change.
    event.target.value = ''
    if (!file || !canvas.current) return
    const turn = (latest.current += 1)
    setResult(null)
    setFailed(false)
    // These are about the soils in one photo, so a new photo asks again.
    setDry(false)
    setSameLight(false)
    try {
      const next = await readPhoto(file, canvas.current)
      if (turn !== latest.current) {
        URL.revokeObjectURL(next.url)
        return
      }
      setPhoto(next)
      setSpots(middle(next))
    } catch {
      if (turn !== latest.current) return
      setPhoto(null)
      setSpots(null)
      setFailed(true)
    }
  }

  function place(side: Side, x: number, y: number) {
    if (!photo) return
    const inside = (value: number, limit: number) =>
      Math.min(limit - radius, Math.max(radius, value))
    const spot = { x: inside(x, photo.width), y: inside(y, photo.height) }
    setResult(null)
    setSpots((now) =>
      now ? (side === 0 ? [spot, now[1]] : [now[0], spot]) : now,
    )
  }

  function pointer(event: PointerEvent<HTMLDivElement>) {
    if (!photo || !spots) return
    const box = event.currentTarget.getBoundingClientRect()
    if (!box.width || !box.height) return
    const x = ((event.clientX - box.left) / box.width) * photo.width
    const y = ((event.clientY - box.top) / box.height) * photo.height
    if (event.type === 'pointerdown') {
      // The nearer circle comes to the finger.
      const [a, b] = spots.map((spot) => Math.hypot(spot.x - x, spot.y - y))
      dragging.current = (a ?? 0) <= (b ?? 0) ? 0 : 1
      event.currentTarget.setPointerCapture?.(event.pointerId)
    }
    if (dragging.current !== null) place(dragging.current, x, y)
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
    const step = Math.max(photo.width, photo.height) * 0.02
    place(side, spots[side].x + move[0] * step, spots[side].y + move[1] * step)
  }

  function resize(next: Size) {
    if (!photo || !spots) return
    const wide = Math.min(photo.width, photo.height) * SIZES[next]
    const inside = (spot: Spot): Spot => ({
      x: Math.min(photo.width - wide, Math.max(wide, spot.x)),
      y: Math.min(photo.height - wide, Math.max(wide, spot.y)),
    })
    setResult(null)
    setSize(next)
    setSpots([inside(spots[0]), inside(spots[1])])
  }

  function compare() {
    const context = canvas.current?.getContext('2d')
    if (!photo || !spots || !context || !dry || !sameLight) return
    if (circlesOverlap(spots[0], spots[1], radius)) {
      setResult({ lightnessGap: null, reason: 'overlap', verdict: 'retake' })
      return
    }
    const pixels = context.getImageData(0, 0, photo.width, photo.height)
    setResult(
      compareSoils(
        cutCircle(pixels, spots[0], radius),
        cutCircle(pixels, spots[1], radius),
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
          Your photo stays on your phone. Nothing is uploaded or saved.
        </p>
        {failed ? (
          <p role="alert">
            That file could not be opened as a photo. Try another.
          </p>
        ) : null}
      </div>

      <canvas aria-hidden="true" hidden ref={canvas} />

      {photo && spots ? (
        <>
          <div className="compare-step">
            <h2>2. Put a circle on each soil</h2>
            <p>Tap or drag. Avoid stones, roots, plants and shadows.</p>
            <div
              className="compare-photo"
              onPointerCancel={() => (dragging.current = null)}
              onPointerDown={pointer}
              onPointerMove={pointer}
              onPointerUp={() => (dragging.current = null)}
            >
              <img alt="Your two soils" draggable={false} src={photo.url} />
              {([0, 1] as const).map((side) => (
                <button
                  aria-label={`Circle ${NAMES[side]}. Move it with the arrow keys.`}
                  className="compare-spot"
                  key={side}
                  onKeyDown={(event) => nudge(event, side)}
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
              <p>Their colours are too alike to say.</p>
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
