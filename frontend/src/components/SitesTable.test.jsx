import { render, screen, within } from '@testing-library/react'
import { expect, test } from 'vitest'
import SitesTable, { ACTIVE, INACTIVE } from './SitesTable.jsx'

const OPEN_SITE = { id: 'a', name: 'Test Clinic', address: '1 Test St', capacity: 50, active: true }
const CLOSED_SITE = { id: 'b', name: 'Closed Clinic', address: '2 Test St', capacity: 75, active: false }
const SITES = [OPEN_SITE, CLOSED_SITE]

// the table row whose text includes this site's name
function rowFor(site) {
  return screen.getByRole('row', { name: new RegExp(site.name) })
}

test('shows one row per site plus the header', () => {
  render(<SitesTable sites={SITES} />)
  expect(screen.getAllByRole('row')).toHaveLength(SITES.length + 1)
})

test('shows the address, capacity and status of a site', () => {
  render(<SitesTable sites={SITES} />)
  const row = rowFor(OPEN_SITE)
  expect(within(row).getByText(OPEN_SITE.address)).toBeTruthy()
  expect(within(row).getByText(String(OPEN_SITE.capacity))).toBeTruthy()
  expect(within(row).getByText(ACTIVE)).toBeTruthy()
})

test('shows inactive for a site that is not active', () => {
  render(<SitesTable sites={SITES} />)
  expect(within(rowFor(CLOSED_SITE)).getByText(INACTIVE)).toBeTruthy()
})

test('shows only the header when there are no sites', () => {
  render(<SitesTable sites={[]} />)
  expect(screen.getAllByRole('row')).toHaveLength(1)
})
