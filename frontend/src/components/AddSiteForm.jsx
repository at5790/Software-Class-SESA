import { useState } from 'react'

// text on the form, exported so tests use the same words
export const LABELS = {
  name: 'Name',
  address: 'Address',
  capacity: 'Capacity',
  latitude: 'Latitude',
  longitude: 'Longitude',
}
export const ADD_BUTTON = 'Add site'

// form for adding a new site, passes it to onAdd
function AddSiteForm({ onAdd }) {
  const [name, setName] = useState('')
  const [address, setAddress] = useState('')
  const [capacity, setCapacity] = useState('')
  const [latitude, setLatitude] = useState('')
  const [longitude, setLongitude] = useState('')

  async function handleSubmit(event) {
    // stop the browser from reloading the page
    event.preventDefault()
    const site = {
      name,
      address,
      capacity: Number(capacity),
      latitude: Number(latitude),
      longitude: Number(longitude),
    }
    // onAdd gives back false if the site wasn't saved, keep the fields so they can fix it
    if ((await onAdd(site)) === false) {
      return
    }
    setName('')
    setAddress('')
    setCapacity('')
    setLatitude('')
    setLongitude('')
  }

  return (
    <form className="add-site-form" onSubmit={handleSubmit}>
      <label>
        {LABELS.name}
        <input value={name} onChange={(e) => setName(e.target.value)} />
      </label>
      <label>
        {LABELS.address}
        <input value={address} onChange={(e) => setAddress(e.target.value)} />
      </label>
      <label>
        {LABELS.capacity}
        <input type="number" value={capacity} onChange={(e) => setCapacity(e.target.value)} />
      </label>
      <label>
        {LABELS.latitude}
        <input type="number" step="any" value={latitude} onChange={(e) => setLatitude(e.target.value)} />
      </label>
      <label>
        {LABELS.longitude}
        <input type="number" step="any" value={longitude} onChange={(e) => setLongitude(e.target.value)} />
      </label>
      <button type="submit">{ADD_BUTTON}</button>
    </form>
  )
}

export default AddSiteForm
