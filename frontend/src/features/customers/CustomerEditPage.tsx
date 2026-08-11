import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { customersApi } from '@/api/customers'
import { Card, Spinner } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import { CustomerForm, toCustomerFormValues, toCustomerRequest, type CustomerFormValues } from './CustomerForm'

export function CustomerEditPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { data: customer, isLoading } = useQuery({
    queryKey: ['customer', id],
    queryFn: () => customersApi.getById(id!).then((r) => r.data.data),
    enabled: !!id,
  })

  if (isLoading) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }
  if (!customer) {
    return <div className="py-12 text-center text-gray-500">Customer not found</div>
  }

  const handleSubmit = async (values: CustomerFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await customersApi.update(id!, toCustomerRequest(values))
      navigate(`/customers/${id}`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to update customer'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to={`/customers/${id}`} className="text-sm text-brand-600">&larr; Back to Customer</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Edit Customer</h1>
      </div>
      <Card>
        <CustomerForm
          key={customer.id}
          initialValues={toCustomerFormValues(customer)}
          submitting={submitting}
          error={error}
          submitLabel="Save Changes"
          onSubmit={handleSubmit}
          backTo={`/customers/${id}`}
        />
      </Card>
    </div>
  )
}
