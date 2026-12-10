import { useState } from 'react'

// text on the form, exported so tests use the same words
export const LABELS = { name: 'Name', address: 'Address', capacity: 'Capacity' }
export const ADD_BUTTON = 'Add site'

// form for adding a new site, passes it to onAdd
function AddSiteForm({ onAdd }) {
  const [name, setName] = useState('')
  const [address, setAddress] = useState('')
  const [capacity, setCapacity] = useState('')

  function handleSubmit(event) {
    // stop the browser from reloading the page
    event.preventDefault()
    onAdd({ name, address, capacity: Number(capacity) })
    setName('')
    setAddress('')
    setCapacity('')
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
      <button type="submit">{ADD_BUTTON}</button>
    </form>
  )
}

export default AddSiteForm
