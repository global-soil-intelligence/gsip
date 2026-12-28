import { existsSync, readFileSync } from 'node:fs'
import { act } from '@testing-library/react'
import { StrictMode } from 'react'
import { hydrateRoot, type Root } from 'react-dom/client'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { App, PAGES, RELATED_PROJECTS, STEWARDSHIP_LINE } from '../src/App'
import { headline, render } from '../src/prerender'

const roots: Root[] = []

afterEach(() => {
  for (const root of roots.splice(0)) act(() => root.unmount())
  document.body.innerHTML = ''
  vi.restoreAllMocks()
})

function structuredData(html: string) {
  const raw =
    /<script type="application\/ld\+json">([\s\S]*?)<\/script>/.exec(
      html,
    )?.[1] ?? ''
  const graph = raw
    ? (JSON.parse(raw)['@graph'] as Array<Record<string, unknown>>)
    : []
  return { graph, raw }
}

describe('prerendered pages (WP-AGENT-1)', () => {
  it('prerenders every page the build emits', () => {
    expect([...PAGES].sort()).toEqual(
      ['about', 'card', 'compare', 'data', 'home', 'methods'].sort(),
    )
  })

  it.each(PAGES)('%s offers a share picture that exists', (page) => {
    const html = readFileSync(
      page === 'home' ? 'index.html' : `${page}/index.html`,
      'utf8',
    )
    const image = /property="og:image"\s+content="[^"]*\/([^"/]+)"/.exec(
      html,
    )?.[1]
    expect(image).toBe('og-phone-photos.png')
    expect(existsSync(`public/${image}`)).toBe(true)
    const alt = /property="og:image:alt"\s+content="([^"]*)"/.exec(html)?.[1]
    expect(alt).toBe(`${headline('home')} Open source, in development.`)
  })

  it.each(PAGES)('%s shows its headline without JavaScript', (page) => {
    const container = document.createElement('div')
    container.innerHTML = render(page)
    const headings = container.querySelectorAll('h1')
    expect(headings).toHaveLength(1)
    expect(headings[0]?.textContent).toBe(headline(page))
  })

  it.each(PAGES)(
    '%s describes the organization, and the dataset where it is offered',
    (page) => {
      const { graph, raw } = structuredData(render(page))
      const types = graph.map((node) => node['@type'])
      expect(types).toContain('Organization')
      expect(types).toContain(page === 'home' ? 'WebSite' : 'WebPage')
      expect(types.includes('Dataset')).toBe(page === 'home' || page === 'data')
      // The data can never close its own script element.
      expect(raw).not.toContain('<')
    },
  )

  it.each(PAGES)(
    '%s links the steward and two sibling projects, and sells nothing (WP-SITE-1I)',
    (page) => {
      const container = document.createElement('div')
      container.innerHTML = render(page)
      const footer = container.querySelector('footer.site-footer')
      const label = [...(footer?.querySelectorAll('.footer-label') ?? [])].find(
        (node) => node.textContent === 'From the steward',
      )
      const links = [...(label?.parentElement?.querySelectorAll('a') ?? [])]

      // Literal expectations against the rendered footer, not the exported list.
      expect(
        links.map((link) => [link.textContent, link.getAttribute('href')]),
      ).toEqual([
        ['VergeCommon', 'https://vergecommon.com/'],
        ['Dendritic Forest Management', 'https://dendriticforest.com/'],
        ['Viridis Conservation', 'https://viridisconservation.com/ecosystem'],
      ])
      expect(RELATED_PROJECTS).toHaveLength(3)
      for (const link of links) {
        const url = new URL(link.getAttribute('href') ?? '')
        expect(url.protocol).toBe('https:')
        expect(url.search).toBe('')
        expect(url.hash).toBe('')
        expect(link.getAttribute('rel')).toBe('noreferrer')
        expect(link.hasAttribute('target')).toBe(false)
      }
      expect(STEWARDSHIP_LINE).toBe('GSIP is stewarded by Viridis North LLC.')
      expect(footer?.querySelector('.footer-legal')?.textContent).toContain(
        'GSIP is stewarded by Viridis North LLC.',
      )

      // No GSIP page states a price or links straight to a checkout, pricing or
      // access-request page, and no link carries a tracking parameter.
      const visible = container.cloneNode(true) as HTMLElement
      for (const script of visible.querySelectorAll('script')) script.remove()
      expect(visible.textContent ?? '').not.toMatch(
        /[$€£]\s?\d|\b(?:USD|EUR|GBP)\s?\d|\bper month\b|\bbuy now\b/i,
      )
      const hrefs = [...container.querySelectorAll('a[href]')].map(
        (anchor) => anchor.getAttribute('href') ?? '',
      )
      expect(
        hrefs.filter((href) =>
          /\/(?:checkout|pricing|project-pricing|land-plans|request-access)(?:[/?#]|$)|\/\/(?:[\w-]+\.)*stripe\.com\//i.test(
            href,
          ),
        ),
      ).toEqual([])
      expect(
        hrefs.filter((href) =>
          /[?&](?:utm_[a-z]+|ref|source|gclid|fbclid|mc_cid)=/i.test(href),
        ),
      ).toEqual([])
    },
  )

  it('licenses the dataset openly and describes estimates, not laboratory results', () => {
    const dataset = structuredData(render('data')).graph.find(
      (node) => node['@type'] === 'Dataset',
    )
    expect(dataset).toMatchObject({
      isAccessibleForFree: true,
      // Structured data and photographs carry different licences; both are declared.
      license: [
        'https://opendatacommons.org/licenses/odbl/1-0/',
        'https://creativecommons.org/licenses/by-sa/4.0/',
      ],
    })
    expect(String(dataset?.conditionsOfAccess)).toMatch(/CC BY-SA 4\.0/)
    expect(String(dataset?.description)).toMatch(/not laboratory results/)
    expect(String(dataset?.description)).toMatch(/never precise points/)
    // No download is claimed: the repository page is not a data file.
    expect(dataset).not.toHaveProperty('distribution')
  })

  it('describes a developing library without inventing spectral coverage or downloads', () => {
    const dataset = structuredData(render('data')).graph.find(
      (node) => node['@type'] === 'Dataset',
    )
    expect(dataset?.creativeWorkStatus).toBe(
      'In development; public releases gated',
    )
    expect(String(dataset?.description)).toMatch(
      /RGB images are not measured spectra/,
    )
    expect(dataset).not.toHaveProperty('spatialCoverage')
    expect(dataset).not.toHaveProperty('distribution')
    const container = document.createElement('div')
    container.innerHTML = render('home')
    expect(container.textContent).toContain(
      'Public capture and library uploads remain closed',
    )
    expect(container.querySelector('h1')?.textContent).toBe(
      'Connect phone photos to measured soil.',
    )
  })

  it.each(PAGES)(
    '%s hydrates the prerendered markup without a mismatch',
    async (page) => {
      const container = document.createElement('div')
      container.innerHTML = render(page)
      document.body.append(container)
      const problems: unknown[] = []
      vi.spyOn(console, 'error').mockImplementation((...args) => {
        problems.push(args)
      })
      await act(async () => {
        roots.push(
          hydrateRoot(
            container,
            <StrictMode>
              <App page={page} />
            </StrictMode>,
            { onRecoverableError: (error) => problems.push(error) },
          ),
        )
      })
      expect(problems).toEqual([])
      expect(container.querySelectorAll('h1')).toHaveLength(1)
      expect(container.querySelector('h1')?.textContent).toBe(headline(page))
    },
  )
})
