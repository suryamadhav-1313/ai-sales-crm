import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { leadsApi } from '@/api/leads'
import { Card, Spinner } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import { LeadForm, toLeadFormValues, toLeadRequest, type LeadFormValues } from './LeadForm'

export function LeadEditPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { data: lead, isLoading } = useQuery({
    queryKey: ['lead', id],
    queryFn: () => leadsApi.getById(id!).then((r) => r.data.data),
    enabled: !!id,
  })

  if (isLoading) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }
  if (!lead) {
    return <div className="py-12 text-center text-gray-500">Lead not found</div>
  }

  const handleSubmit = async (values: LeadFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await leadsApi.update(id!, toLeadRequest(values))
      navigate(`/leads/${id}`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to update lead'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to={`/leads/${id}`} className="text-sm text-brand-600">&larr; Back to Lead</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Edit Lead</h1>
      </div>
      <Card>
        <LeadForm
          key={lead.id}
          initialValues={toLeadFormValues(lead)}
          submitting={submitting}
          error={error}
          submitLabel="Save Changes"
          onSubmit={handleSubmit}
          backTo={`/leads/${id}`}
        />
      </Card>
    </div>
  )
}
