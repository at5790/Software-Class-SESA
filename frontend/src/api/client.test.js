import { afterEach, expect, test, vi } from 'vitest'
import {
  API_URL, CAMPAIGNS_PATH, COUNTY_ARG, DELETE, HELLO_PATH, JSON_HEADERS, MESSAGE_KEY, NO_CONTENT, POINT, POST,
  PUT, SITES_KEY, SITES_PATH, STATES_PATH,
  addCampaign, addSite, deleteSite, getHello, getJson, getSites, getStates, newSite, sendJson, updateSite,
} from './client.js'

const OK_STATUS = 200
const CREATED_STATUS = 201
const BAD_STATUS = 400
const ERROR_STATUS = 500
const BODY = { message: 'hi' }
const COUNTY = '36061'
const STATE = '36'
const LATITUDE = 40.71
const LONGITUDE = -74.0
const SITES = [{ id: '1', name: 'Test Pharmacy' }]
const NEW_SITE = { name: 'Test Clinic', capacity: 100 }
const SAVED_SITE = { ...NEW_SITE, id: '2' }
const CHANGES = { capacity: 50 }
const REASON = 'capacity must be a whole number of at least 0'
const CAMPAIGN = { available_doses: 1000, mobile_units: 3, max_sites: 5, radius: 2.5 }
const SAVED_CAMPAIGN = { ...CAMPAIGN, id: '3', status: 'Draft', version: 1 }

// swap in a fake fetch that returns the given status and body
function mockFetch(status, body) {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: status < BAD_STATUS,
    status,
    json: async () => body,
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('the backend url comes from the env file', () => {
  expect(API_URL).toBe(import.meta.env.VITE_API_URL)
})

test('getJson returns the response data', async () => {
  mockFetch(OK_STATUS, BODY)
  expect(await getJson(HELLO_PATH)).toEqual(BODY)
})

test('getJson calls the backend url', async () => {
  const fetchMock = mockFetch(OK_STATUS, BODY)
  await getJson(STATES_PATH)
  expect(fetchMock).toHaveBeenCalledWith(`${API_URL}${STATES_PATH}`)
})

test('getJson throws when the backend returns an error', async () => {
  mockFetch(ERROR_STATUS, BODY)
  await expect(getJson(HELLO_PATH)).rejects.toThrow(String(ERROR_STATUS))
})

test('getJson throws when the backend is down', async () => {
  const error = new TypeError()
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(error))
  await expect(getJson(HELLO_PATH)).rejects.toBe(error)
})

test('getHello and getStates call the right endpoints', async () => {
  const fetchMock = mockFetch(OK_STATUS, BODY)
  await getHello()
  await getStates()
  expect(fetchMock).toHaveBeenNthCalledWith(1, `${API_URL}${HELLO_PATH}`)
  expect(fetchMock).toHaveBeenNthCalledWith(2, `${API_URL}${STATES_PATH}`)
})

test('getSites asks for one county and returns the sites list', async () => {
  const fetchMock = mockFetch(OK_STATUS, { [SITES_KEY]: SITES })
  expect(await getSites(COUNTY)).toEqual(SITES)
  expect(fetchMock).toHaveBeenCalledWith(`${API_URL}${SITES_PATH}?${COUNTY_ARG}=${COUNTY}`)
})

test('addSite posts the site as json and returns the saved site', async () => {
  const fetchMock = mockFetch(CREATED_STATUS, SAVED_SITE)
  expect(await addSite(NEW_SITE)).toEqual(SAVED_SITE)
  expect(fetchMock).toHaveBeenCalledWith(`${API_URL}${SITES_PATH}`, {
    method: POST,
    headers: JSON_HEADERS,
    body: JSON.stringify(NEW_SITE),
  })
})

test('updateSite puts the changes to that site', async () => {
  const fetchMock = mockFetch(OK_STATUS, { ...SAVED_SITE, ...CHANGES })
  await updateSite(SAVED_SITE.id, CHANGES)
  expect(fetchMock).toHaveBeenCalledWith(`${API_URL}${SITES_PATH}/${SAVED_SITE.id}`,
    expect.objectContaining({ method: PUT, body: JSON.stringify(CHANGES) }))
})

test('deleteSite deletes that site and returns nothing', async () => {
  const fetchMock = mockFetch(NO_CONTENT)
  expect(await deleteSite(SAVED_SITE.id)).toBeNull()
  expect(fetchMock).toHaveBeenCalledWith(`${API_URL}${SITES_PATH}/${SAVED_SITE.id}`,
    expect.objectContaining({ method: DELETE }))
})

test('sendJson throws the reason the server gives', async () => {
  mockFetch(BAD_STATUS, { [MESSAGE_KEY]: REASON })
  await expect(sendJson(POST, SITES_PATH, NEW_SITE)).rejects.toThrow(REASON)
})

test('sendJson throws the status when the error has no json', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
    ok: false,
    status: ERROR_STATUS,
    json: async () => { throw new SyntaxError() },
  }))
  await expect(sendJson(POST, SITES_PATH, NEW_SITE)).rejects.toThrow(String(ERROR_STATUS))
})

test('newSite adds the location, county, state and active the server needs', () => {
  const form = { ...NEW_SITE, latitude: LATITUDE, longitude: LONGITUDE }
  expect(newSite(form, COUNTY)).toEqual({
    ...NEW_SITE,
    location: { type: POINT, coordinates: [LONGITUDE, LATITUDE] },
    county_fips: COUNTY,
    state_fips: STATE,
    active: true,
  })
})

test('addCampaign posts the campaign as json and returns the saved one', async () => {
  const fetchMock = mockFetch(CREATED_STATUS, SAVED_CAMPAIGN)
  expect(await addCampaign(CAMPAIGN)).toEqual(SAVED_CAMPAIGN)
  expect(fetchMock).toHaveBeenCalledWith(`${API_URL}${CAMPAIGNS_PATH}`, {
    method: POST,
    headers: JSON_HEADERS,
    body: JSON.stringify(CAMPAIGN),
  })
})
