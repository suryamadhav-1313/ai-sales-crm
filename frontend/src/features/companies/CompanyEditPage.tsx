import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { companiesApi } from '@/api/companies'
import { Card, Spinner } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import { CompanyForm, toCompanyFormValues, toCompanyRequest, type CompanyFormValues } from './CompanyForm'

export function CompanyEditPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { data: company, isLoading } = useQuery({
    queryKey: ['company', id],
    queryFn: () => companiesApi.getById(id!).then((r) => r.data.data),
    enabled: !!id,
  })

  if (isLoading) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }
  if (!company) {
    return <div className="py-12 text-center text-gray-500">Company not found</div>
  }

  const handleSubmit = async (values: CompanyFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await companiesApi.update(id!, toCompanyRequest(values))
      navigate(`/companies/${id}`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to update company'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to={`/companies/${id}`} className="text-sm text-brand-600">&larr; Back to Company</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Edit Company</h1>
      </div>
      <Card>
        <CompanyForm
          key={company.id}
          initialValues={toCompanyFormValues(company)}
          submitting={submitting}
          error={error}
          submitLabel="Save Changes"
          onSubmit={handleSubmit}
          backTo={`/companies/${id}`}
        />
      </Card>
    </div>
  )
}
