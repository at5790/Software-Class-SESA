// backend url, set in .env.development (online) or .env.localapi (local)
export const API_URL = import.meta.env.VITE_API_URL
// just the server name, like summant.pythonanywhere.com
export const API_HOST = new URL(API_URL).host

// paths and query arg match server/endpoints.py
export const HELLO_PATH = '/hello'
export const STATES_PATH = '/states'
export const SITES_PATH = '/vaccination-sites'
export const CAMPAIGNS_PATH = '/campaigns'
export const COUNTY_ARG = 'county'

// key the sites list comes under, SITES_RESP in endpoints.py
export const SITES_KEY = 'Sites'

// http methods for changing data
export const POST = 'POST'
export const PUT = 'PUT'
export const DELETE = 'DELETE'
export const JSON_HEADERS = { 'Content-Type': 'application/json' }
// a delete sends back this status and no body
export const NO_CONTENT = 204
// key flask-restx puts the error reason under
export const MESSAGE_KEY = 'message'

// get json from the backend, throws if the request fails
export async function getJson(path) {
  const resp = await fetch(`${API_URL}${path}`)
  if (!resp.ok) {
    throw new Error(`GET ${path} failed with status ${resp.status}`)
  }
  return resp.json()
}

export function getHello() {
  return getJson(HELLO_PATH)
}

export function getStates() {
  return getJson(STATES_PATH)
}

// sites in one county, county is a 5 digit fips code like 36061
export async function getSites(county) {
  const data = await getJson(`${SITES_PATH}?${COUNTY_ARG}=${county}`)
  return data[SITES_KEY]
}

// send json to the backend, throws with the server's reason if it says no
export async function sendJson(method, path, body) {
  const resp = await fetch(`${API_URL}${path}`, {
    method,
    headers: JSON_HEADERS,
    body: JSON.stringify(body),
  })
  if (!resp.ok) {
    // some errors, like a crash, don't send json back
    const data = await resp.json().catch(() => ({}))
    throw new Error(data[MESSAGE_KEY] ?? `${method} ${path} failed with status ${resp.status}`)
  }
  if (resp.status === NO_CONTENT) {
    return null
  }
  return resp.json()
}

// geojson point type, POINT in geo/points.py
export const POINT = 'Point'
// a county fips code starts with its state's 2 digits
const STATE_FIPS_LENGTH = 2

// turns the add site form into what the server wants
// geojson puts longitude first
export function newSite({ latitude, longitude, ...fields }, county) {
  return {
    ...fields,
    location: { type: POINT, coordinates: [longitude, latitude] },
    county_fips: county,
    state_fips: county.slice(0, STATE_FIPS_LENGTH),
    active: true,
  }
}

// saves a new site and returns it with the id the server gave it
export function addSite(site) {
  return sendJson(POST, SITES_PATH, site)
}

// only send the fields that changed
export function updateSite(id, changes) {
  return sendJson(PUT, `${SITES_PATH}/${id}`, changes)
}

export function deleteSite(id) {
  return sendJson(DELETE, `${SITES_PATH}/${id}`)
}

// saves a campaign as a draft and returns it with its id, status and version
export function addCampaign(campaign) {
  return sendJson(POST, CAMPAIGNS_PATH, campaign)
}
