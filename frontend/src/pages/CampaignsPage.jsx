import { useState } from 'react'
import { addCampaign } from '../api/client.js'
import CampaignForm, { LABELS, OBJECTIVES } from '../components/CampaignForm.jsx'
import { DEFAULT_COUNTY } from './SitesPage.jsx'

export const READY_TITLE = 'Campaign saved'
export const STATUS_LABEL = 'Status'
export const SAVE_ERROR_MSG = 'Could not save campaign'

// enter the campaign limits, saves them on the server and shows what it kept
function CampaignsPage() {
  const [campaign, setCampaign] = useState(null)
  const [saveError, setSaveError] = useState(null)

  // campaigns are for the same demo county as the sites page
  async function saveCampaign(form) {
    try {
      setCampaign(await addCampaign({ ...form, county: DEFAULT_COUNTY }))
      setSaveError(null)
    } catch (err) {
      setCampaign(null)
      setSaveError(err.message)
    }
  }

  return (
    <section>
      <h2>Campaigns</h2>
      <CampaignForm onSubmit={saveCampaign} />
      {saveError && <p className="error">{`${SAVE_ERROR_MSG}: ${saveError}`}</p>}
      {campaign && (
        <div className="campaign-summary">
          <h3>{READY_TITLE}</h3>
          <ul>
            <li>{`${LABELS.available_doses}: ${campaign.available_doses}`}</li>
            <li>{`${LABELS.mobile_units}: ${campaign.mobile_units}`}</li>
            <li>{`${LABELS.max_sites}: ${campaign.max_sites}`}</li>
            <li>{`${LABELS.radius}: ${campaign.radius}`}</li>
            <li>{`${LABELS.objective}: ${OBJECTIVES[campaign.objective]}`}</li>
            <li>{`${STATUS_LABEL}: ${campaign.status}`}</li>
          </ul>
        </div>
      )}
    </section>
  )
}

export default CampaignsPage
