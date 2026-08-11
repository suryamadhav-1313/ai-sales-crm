import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { leadsApi } from '@/api/leads'
import { Card } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import { LeadForm, toLeadRequest, type LeadFormValues } from './LeadForm'

export function LeadCreatePage() {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (values: LeadFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      const res = await leadsApi.create(toLeadRequest(values))
      navigate(`/leads/${res.data.data.id}`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create lead'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/leads" className="text-sm text-brand-600">&larr; Back to Leads</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Add Lead</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Create a new lead</p>
      </div>
      <Card>
        <LeadForm
          submitting={submitting}
          error={error}
          submitLabel="Create Lead"
          onSubmit={handleSubmit}
          backTo="/leads"
        />
      </Card>
    </div>
  )
}
