import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'
import AddSiteForm, { ADD_BUTTON, LABELS } from './AddSiteForm.jsx'

const NEW_SITE = { name: 'New Clinic', address: '5 New St', capacity: 80 }

// fill in every field and click add
async function fillAndSubmit(user) {
  await user.type(screen.getByLabelText(LABELS.name), NEW_SITE.name)
  await user.type(screen.getByLabelText(LABELS.address), NEW_SITE.address)
  await user.type(screen.getByLabelText(LABELS.capacity), String(NEW_SITE.capacity))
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
