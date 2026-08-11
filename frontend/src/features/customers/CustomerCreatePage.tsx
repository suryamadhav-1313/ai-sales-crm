import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { customersApi } from '@/api/customers'
import { Card } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import { CustomerForm, toCustomerRequest, type CustomerFormValues } from './CustomerForm'

export function CustomerCreatePage() {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (values: CustomerFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      const res = await customersApi.create(toCustomerRequest(values))
      navigate(`/customers/${res.data.data.id}`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create customer'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/customers" className="text-sm text-brand-600">&larr; Back to Customers</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Add Customer</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Create a new customer record</p>
      </div>
      <Card>
        <CustomerForm
          submitting={submitting}
          error={error}
          submitLabel="Create Customer"
          onSubmit={handleSubmit}
          backTo="/customers"
        />
      </Card>
    </div>
  )
}
