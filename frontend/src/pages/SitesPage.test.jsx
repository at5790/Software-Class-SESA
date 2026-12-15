import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import { COUNTY_ARG, MESSAGE_KEY, POST, SITES_KEY, newSite } from '../api/client.js'
import { ADD_BUTTON, LABELS } from '../components/AddSiteForm.jsx'
import { ACTIVE } from '../components/SitesTable.jsx'
import mockSites from '../data/mockSites.js'
import SitesPage, { ADD_ERROR_MSG, DEFAULT_COUNTY, ERROR_MSG, LOADING_MSG } from './SitesPage.jsx'

const OK_STATUS = 200
const CREATED_STATUS = 201
const BAD_STATUS = 400
const NEW_SITE = {
  name: 'New Clinic',
  address: '5 New St',
  capacity: 80,
  latitude: 42.1,
  longitude: -75.9,
}
const SAVED_ID = 'new-id'
const REASON = 'location is too far from the county'

// fake response with this status and json body
function reply(status, body) {
  return { ok: status < BAD_STATUS, status, json: async () => body }
}

// fake backend: gets answer with the mock sites, posts with the given reply
function mockSitesFetch(postReply = reply(CREATED_STATUS, {})) {
  const fetchMock = vi.fn(async (url, options) =>
    options?.method === POST ? postReply : reply(OK_STATUS, { [SITES_KEY]: mockSites }))
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

// wait for the sites, then fill in the form and click add
async function addNewSite(user) {
  await screen.findByText(mockSites[0].name)
  for (const [field, label] of Object.entries(LABELS)) {
    await user.type(screen.getByLabelText(label), String(NEW_SITE[field]))
  }
  await user.click(screen.getByRole('button', { name: ADD_BUTTON }))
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
  expect(fetchMock.mock.calls[0][0]).toContain(`${COUNTY_ARG}=${DEFAULT_COUNTY}`)
})

test('shows an error when the sites cannot be loaded', async () => {
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
  render(<SitesPage />)
  expect(await screen.findByText(ERROR_MSG)).toBeTruthy()
})

test('adding a site saves it on the server and shows the saved row', async () => {
  const saved = { ...newSite(NEW_SITE, DEFAULT_COUNTY), id: SAVED_ID }
  const fetchMock = mockSitesFetch(reply(CREATED_STATUS, saved))
  const user = userEvent.setup()
  render(<SitesPage />)
  await addNewSite(user)
  const row = await screen.findByRole('row', { name: new RegExp(NEW_SITE.name) })
  expect(within(row).getByText(ACTIVE)).toBeTruthy()
  expect(screen.getAllByRole('row')).toHaveLength(mockSites.length + 2)
  // the second call is the post, with the county filled in
  const [, options] = fetchMock.mock.calls[1]
  expect(JSON.parse(options.body)).toEqual(newSite(NEW_SITE, DEFAULT_COUNTY))
})

test('shows the server reason when a site is rejected', async () => {
  mockSitesFetch(reply(BAD_STATUS, { [MESSAGE_KEY]: REASON }))
  const user = userEvent.setup()
  render(<SitesPage />)
  await addNewSite(user)
  expect(await screen.findByText(`${ADD_ERROR_MSG}: ${REASON}`)).toBeTruthy()
  expect(screen.getAllByRole('row')).toHaveLength(mockSites.length + 1)
})
