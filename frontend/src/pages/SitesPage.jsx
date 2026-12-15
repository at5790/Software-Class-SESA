import { useEffect, useState } from 'react'
import { addSite, getSites, newSite } from '../api/client.js'
import AddSiteForm from '../components/AddSiteForm.jsx'
import SitesTable from '../components/SitesTable.jsx'

// broome county, the demo county, until there's a county picker
export const DEFAULT_COUNTY = '36007'
export const LOADING_MSG = 'Loading sites…'
export const ERROR_MSG = 'Could not load sites'
export const ADD_ERROR_MSG = 'Could not add site'

// lists the vaccination sites from the backend
function SitesPage() {
  const [sites, setSites] = useState([])
  const [status, setStatus] = useState('loading')
  const [addError, setAddError] = useState(null)

  // load the sites once when the page opens
  useEffect(() => {
    getSites(DEFAULT_COUNTY)
      .then((loaded) => {
        setSites(loaded)
        setStatus('loaded')
      })
      .catch(() => setStatus('error'))
  }, [])

  // saves the site on the server, gives back false if the server says no
  async function saveSite(form) {
    try {
      const saved = await addSite(newSite(form, DEFAULT_COUNTY))
      setSites((current) => [...current, saved])
      setAddError(null)
      return true
    } catch (err) {
      setAddError(err.message)
      return false
    }
  }

  return (
    <section>
      <h2>Sites</h2>
      <AddSiteForm onAdd={saveSite} />
      {addError && <p className="error">{`${ADD_ERROR_MSG}: ${addError}`}</p>}
      {status === 'loading' && <p>{LOADING_MSG}</p>}
      {status === 'error' && <p className="error">{ERROR_MSG}</p>}
      {status !== 'loading' && <SitesTable sites={sites} />}
    </section>
  )
}

export default SitesPage
