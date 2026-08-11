import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { companiesApi } from '@/api/companies'
import { Card } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import { CompanyForm, toCompanyRequest, type CompanyFormValues } from './CompanyForm'

export function CompanyCreatePage() {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (values: CompanyFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      const res = await companiesApi.create(toCompanyRequest(values))
      navigate(`/companies/${res.data.data.id}`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create company'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/companies" className="text-sm text-brand-600">&larr; Back to Companies</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Add Company</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Create a new company and organization</p>
      </div>
      <Card>
        <CompanyForm
          submitting={submitting}
          error={error}
          submitLabel="Create Company"
          onSubmit={handleSubmit}
          backTo="/companies"
        />
      </Card>
    </div>
  )
}
