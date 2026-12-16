import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import { MESSAGE_KEY } from '../api/client.js'
import { LABELS, SUBMIT_BUTTON } from '../components/CampaignForm.jsx'
import CampaignsPage, { READY_TITLE, SAVE_ERROR_MSG, STATUS_LABEL } from './CampaignsPage.jsx'
import { DEFAULT_COUNTY } from './SitesPage.jsx'

const CREATED_STATUS = 201
const BAD_STATUS = 400
const DOSES = 1000
const RADIUS = 2.5
const DRAFT = 'Draft'
const REASON = 'available_doses must be a whole number within MongoDB range'

// fake backend that answers the post with this status and body
function mockSave(status, body) {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: status < BAD_STATUS,
    status,
    json: async () => body,
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

// type the doses and radius, then click create
async function fillAndSubmit() {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText(LABELS.available_doses), String(DOSES))
  await user.type(screen.getByLabelText(LABELS.radius), String(RADIUS))
  await user.click(screen.getByRole('button', { name: SUBMIT_BUTTON }))
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('shows no summary before a campaign is created', () => {
  render(<CampaignsPage />)
  expect(screen.queryByText(READY_TITLE)).toBeNull()
})

test('saves the campaign for the default county and shows what the server kept', async () => {
  // the server echoes back what was sent, plus its own fields
  const fetchMock = vi.fn(async (url, options) => ({
    ok: true,
    status: CREATED_STATUS,
    json: async () => ({ ...JSON.parse(options.body), status: DRAFT }),
  }))
  vi.stubGlobal('fetch', fetchMock)
  render(<CampaignsPage />)
  await fillAndSubmit()
  expect(await screen.findByText(READY_TITLE)).toBeTruthy()
  expect(screen.getByText(`${LABELS.available_doses}: ${DOSES}`)).toBeTruthy()
  expect(screen.getByText(`${LABELS.radius}: ${RADIUS}`)).toBeTruthy()
  expect(screen.getByText(`${STATUS_LABEL}: ${DRAFT}`)).toBeTruthy()
  const [, options] = fetchMock.mock.calls[0]
  expect(JSON.parse(options.body).county).toBe(DEFAULT_COUNTY)
})

test('shows the server reason when a campaign is rejected', async () => {
  mockSave(BAD_STATUS, { [MESSAGE_KEY]: REASON })
  render(<CampaignsPage />)
  await fillAndSubmit()
  expect(await screen.findByText(`${SAVE_ERROR_MSG}: ${REASON}`)).toBeTruthy()
  expect(screen.queryByText(READY_TITLE)).toBeNull()
})
