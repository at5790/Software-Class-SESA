import { render, screen, within } from '@testing-library/react'
import { expect, test } from 'vitest'
import mockResult from '../data/mockResult.js'
import { formatCount, formatPercent } from '../format.js'
import ResultsPage, { STAT_LABELS } from './ResultsPage.jsx'

const { metrics } = mockResult

// the stat box with this label
function statFor(label) {
  return screen.getByRole('group', { name: label })
}

test('shows coverage before and after', () => {
  render(<ResultsPage />)
  const before = formatPercent(metrics.baseline_coverage_pct)
  const after = formatPercent(metrics.post_coverage_pct)
  expect(within(statFor(STAT_LABELS.before)).getByText(before)).toBeTruthy()
  expect(within(statFor(STAT_LABELS.after)).getByText(after)).toBeTruthy()
})

test('shows people reached with a comma', () => {
  render(<ResultsPage />)
  const reached = formatCount(metrics.additional_population)
  expect(within(statFor(STAT_LABELS.reached)).getByText(reached)).toBeTruthy()
})

test('shows sites selected and doses', () => {
  render(<ResultsPage />)
  const sites = String(metrics.sites_selected)
  expect(within(statFor(STAT_LABELS.sites)).getByText(sites)).toBeTruthy()
  const allocated = formatCount(metrics.doses_allocated)
  expect(within(statFor(STAT_LABELS.allocated)).getByText(allocated)).toBeTruthy()
  const unused = formatCount(metrics.doses_unused)
  expect(within(statFor(STAT_LABELS.unused)).getByText(unused)).toBeTruthy()
})

test('shows a table row for each selected site', () => {
  render(<ResultsPage />)
  for (const site of mockResult.selected_sites) {
    expect(screen.getByRole('cell', { name: site.site_id })).toBeTruthy()
  }
})
