import { render, screen, within } from '@testing-library/react'
import { expect, test } from 'vitest'
import { formatCount } from '../format.js'
import SelectedSitesTable, { NO_SITES_MSG } from './SelectedSitesTable.jsx'

const BIG_SITE = { site_id: 's1', new_area_ids: ['a1', 'a2'], gain: 4500, doses: 300 }
const SMALL_SITE = { site_id: 's2', new_area_ids: ['a3'], gain: 800, doses: 50 }
const SITES = [BIG_SITE, SMALL_SITE]

test('shows one row per selected site plus the header', () => {
  render(<SelectedSitesTable sites={SITES} />)
  expect(screen.getAllByRole('row')).toHaveLength(SITES.length + 1)
})

test('shows people reached, doses and areas for a site', () => {
  render(<SelectedSitesTable sites={SITES} />)
  const row = screen.getByRole('row', { name: new RegExp(BIG_SITE.site_id) })
  expect(within(row).getByText(formatCount(BIG_SITE.gain))).toBeTruthy()
  expect(within(row).getByText(formatCount(BIG_SITE.doses))).toBeTruthy()
  // one area covered per area id
  expect(within(row).getByText(String(BIG_SITE.new_area_ids.length))).toBeTruthy()
})

test('shows a message when no sites were selected', () => {
  render(<SelectedSitesTable sites={[]} />)
  expect(screen.getByText(NO_SITES_MSG)).toBeTruthy()
  expect(screen.queryByRole('table')).toBeNull()
})
