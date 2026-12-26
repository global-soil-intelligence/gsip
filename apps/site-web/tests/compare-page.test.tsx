import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { App } from '../src/App'
import { ANSWERS, FIXES } from '../src/CompareTool'

describe('compare page (SPEC §19)', () => {
  it('never gives an amount, a grade or advice in its answer', () => {
    expect(Object.keys(ANSWERS).sort()).toEqual(
      ['first', 'retake', 'second', 'too_close'].sort(),
    )
    for (const text of [...Object.values(ANSWERS), ...Object.values(FIXES)])
      expect(text).not.toMatch(/\d|%|percent|grade|score|should add|laborator/i)
  })

  it('shows its limits before a photo is chosen', () => {
    render(<App page="compare" />)
    const text = document.body.textContent ?? ''
    for (const limit of [
      'An early version',
      '92 to 93% of the time',
      '26 to 44% of pairs',
      '74 to 79% of the time',
      'on soils photographed outdoors',
      'Damp soil and dark minerals can fool it',
      'is not a laboratory result',
      'This page does not upload or save it',
    ])
      expect(text).toContain(limit)
    expect(screen.queryByRole('button', { name: 'Compare' })).toBeNull()
  })

  it('is offered on the home page', () => {
    render(<App page="home" />)
    const links = screen.getAllByRole('link', { name: 'Compare two soils' })
    expect(links).toHaveLength(2)
    for (const link of links)
      expect(link.getAttribute('href')).toBe('./compare/')
  })
})
