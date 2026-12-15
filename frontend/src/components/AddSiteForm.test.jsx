import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'
import AddSiteForm, { ADD_BUTTON, LABELS } from './AddSiteForm.jsx'

const NEW_SITE = {
  name: 'New Clinic',
  address: '5 New St',
  capacity: 80,
  latitude: 42.1,
  longitude: -75.9,
}

// fill in every field and click add
async function fillAndSubmit(user) {
  for (const [field, label] of Object.entries(LABELS)) {
    await user.type(screen.getByLabelText(label), String(NEW_SITE[field]))
  }
  await user.click(screen.getByRole('button', { name: ADD_BUTTON }))
}

test('passes the typed site to onAdd', async () => {
  const user = userEvent.setup()
  const onAdd = vi.fn()
  render(<AddSiteForm onAdd={onAdd} />)
  await fillAndSubmit(user)
  expect(onAdd).toHaveBeenCalledWith(NEW_SITE)
})

test('clears the fields after adding', async () => {
  const user = userEvent.setup()
  render(<AddSiteForm onAdd={vi.fn()} />)
  await fillAndSubmit(user)
  for (const label of Object.values(LABELS)) {
    expect(screen.getByLabelText(label).value).toBe('')
  }
})

test('keeps the fields when the site was not saved', async () => {
  const user = userEvent.setup()
  render(<AddSiteForm onAdd={vi.fn().mockResolvedValue(false)} />)
  await fillAndSubmit(user)
  expect(screen.getByLabelText(LABELS.name).value).toBe(NEW_SITE.name)
})
