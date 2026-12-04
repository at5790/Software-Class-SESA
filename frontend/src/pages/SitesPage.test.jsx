import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import { SITES_KEY } from '../api/client.js'
import mockSites from '../data/mockSites.js'
import SitesPage, { DEFAULT_COUNTY, ERROR_MSG, LOADING_MSG } from './SitesPage.jsx'

// fake backend that answers with the mock sites
function mockSitesFetch() {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({ [SITES_KEY]: mockSites }),
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('shows loading while waiting for the backend', () => {
  // fetch that never answers
  vi.stubGlobal('fetch', vi.fn(() => new Promise(() => {})))
  render(<SitesPage />)
  expect(screen.getByText(LOADING_MSG)).toBeTruthy()
})

test('shows the sites from the backend', async () => {
  mockSitesFetch()
  render(<SitesPage />)
  for (const site of mockSites) {
    expect(await screen.findByText(site.name)).toBeTruthy()
  }
  // +1 for the header row
  expect(screen.getAllByRole('row')).toHaveLength(mockSites.length + 1)
  expect(screen.queryByText(LOADING_MSG)).toBeNull()
})

test('asks the backend for the default county', async () => {
  const fetchMock = mockSitesFetch()
  render(<SitesPage />)
  await screen.findByText(mockSites[0].name)
  expect(fetchMock.mock.calls[0][0]).toContain(`county=${DEFAULT_COUNTY}`)
})

test('shows an error when the sites cannot be loaded', async () => {
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
  render(<SitesPage />)
  expect(await screen.findByText(ERROR_MSG)).toBeTruthy()
})

test('adding a site puts a new active row in the table', async () => {
  mockSitesFetch()
  const user = userEvent.setup()
  render(<SitesPage />)
  // wait for the sites to load first
  await screen.findByText(mockSites[0].name)
  await user.type(screen.getByLabelText('Name'), 'New Clinic')
  await user.type(screen.getByLabelText('Address'), '5 New St')
  await user.type(screen.getByLabelText('Capacity'), '80')
  await user.click(screen.getByRole('button', { name: 'Add site' }))
  expect(screen.getAllByRole('row')).toHaveLength(mockSites.length + 2)
  const row = screen.getByText('New Clinic').closest('tr')
  expect(within(row).getByText('Active')).toBeTruthy()
})
