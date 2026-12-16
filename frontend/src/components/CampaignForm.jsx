import { useState } from 'react'

// field names match campaign_model in server/endpoints.py
export const LABELS = {
  available_doses: 'Available doses',
  mobile_units: 'Mobile units',
  max_sites: 'Max sites',
  radius: 'Radius (km)',
  objective: 'Objective',
}

export const NUMBER_FIELDS = ['available_doses', 'mobile_units', 'max_sites', 'radius']

// only one optimizer for now
export const DEFAULT_OBJECTIVE = 'max_coverage'
export const OBJECTIVES = { [DEFAULT_OBJECTIVE]: 'Maximum coverage' }
export const SUBMIT_BUTTON = 'Create campaign'

export const NEGATIVE_ERROR = 'cannot be negative'
export const RADIUS_ERROR = 'Radius must be more than 0'

// these can be 0 but not below
const COUNT_FIELDS = ['available_doses', 'mobile_units', 'max_sites']
// counts are whole numbers, the radius can have decimals
const WHOLE_STEP = 1
const ANY_STEP = 'any'

// quick check before sending, null means it's fine
// the server checks the rest in campaigns/query.py
export function validateCampaign(campaign) {
  for (const name of COUNT_FIELDS) {
    if (campaign[name] < 0) {
      return `${LABELS[name]} ${NEGATIVE_ERROR}`
    }
  }
  if (campaign.radius <= 0) {
    return RADIUS_ERROR
  }
  return null
}

const EMPTY = {
  available_doses: '',
  mobile_units: '',
  max_sites: '',
  radius: '',
  objective: DEFAULT_OBJECTIVE,
}

// form for the campaign limits, passes the campaign to onSubmit
function CampaignForm({ onSubmit }) {
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState(null)

  // one handler for every field, uses the input's name
  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  function handleSubmit(event) {
    event.preventDefault()
    const campaign = { objective: form.objective }
    for (const name of NUMBER_FIELDS) {
      campaign[name] = Number(form[name])
    }
    // don't send a bad campaign, show what's wrong instead
    const problem = validateCampaign(campaign)
    setError(problem)
    if (!problem) {
      onSubmit(campaign)
    }
  }

  return (
    <form className="campaign-form" onSubmit={handleSubmit}>
      {NUMBER_FIELDS.map((name) => (
        <label key={name}>
          {LABELS[name]}
          <input
            type="number"
            step={COUNT_FIELDS.includes(name) ? WHOLE_STEP : ANY_STEP}
            name={name}
            value={form[name]}
            onChange={handleChange}
          />
        </label>
      ))}
      <label>
        {LABELS.objective}
        <select name="objective" value={form.objective} onChange={handleChange}>
          {Object.entries(OBJECTIVES).map(([value, text]) => (
            <option key={value} value={value}>{text}</option>
          ))}
        </select>
      </label>
      <button type="submit">{SUBMIT_BUTTON}</button>
      {error && <p className="error">{error}</p>}
    </form>
  )
}

export default CampaignForm
