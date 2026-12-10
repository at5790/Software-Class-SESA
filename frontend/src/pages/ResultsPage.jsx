import SelectedSitesTable from '../components/SelectedSitesTable.jsx'
import mockResult from '../data/mockResult.js'
import { formatCount, formatPercent } from '../format.js'

// labels for the stat boxes, exported so tests use the same words
export const STAT_LABELS = {
  before: 'Coverage before',
  after: 'Coverage after',
  reached: 'People newly reached',
  sites: 'Sites selected',
  allocated: 'Doses allocated',
  unused: 'Doses unused',
}

// shows what the optimizer picked, using a mock result for now
function ResultsPage() {
  const { metrics } = mockResult
  const stats = [
    [STAT_LABELS.before, formatPercent(metrics.baseline_coverage_pct)],
    [STAT_LABELS.after, formatPercent(metrics.post_coverage_pct)],
    [STAT_LABELS.reached, formatCount(metrics.additional_population)],
    [STAT_LABELS.sites, metrics.sites_selected],
    [STAT_LABELS.allocated, formatCount(metrics.doses_allocated)],
    [STAT_LABELS.unused, formatCount(metrics.doses_unused)],
  ]

  return (
    <section>
      <h2>Results</h2>
      <div className="result-stats">
        {stats.map(([label, value]) => (
          // role and aria-label let tests and screen readers find a box by its label
          <div className="stat" key={label} role="group" aria-label={label}>
            <span className="stat-value">{value}</span>
            <span className="stat-label">{label}</span>
          </div>
        ))}
      </div>
      <h3>Selected sites</h3>
      <SelectedSitesTable sites={mockResult.selected_sites} />
    </section>
  )
}

export default ResultsPage
