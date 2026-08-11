import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { useQuery } from '@tanstack/react-query'
import { contactsApi } from '@/api/contacts'
import { customersApi } from '@/api/customers'
import { Button, Card, CardContent, Input, Select, Spinner } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'
import type { ContactType } from './types'

interface ContactFormValues {
  type: ContactType
  value: string
  isPrimary: boolean
}

const typeOptions: { label: string; value: ContactType }[] = [
  { label: 'Email', value: 'email' },
  { label: 'Phone', value: 'phone' },
  { label: 'Mobile', value: 'mobile' },
  { label: 'LinkedIn', value: 'linkedin' },
  { label: 'Twitter', value: 'twitter' },
  { label: 'Other', value: 'other' },
]

const typePlaceholders: Record<ContactType, string> = {
  email: 'jane.doe@example.com',
  phone: '+1 555 000 0000',
  mobile: '+1 555 000 0000',
  linkedin: 'https://linkedin.com/in/janedoe',
  twitter: '@janedoe',
  other: 'Contact value',
}

export function ContactCreatePage() {
  const { customerId } = useParams<{ customerId: string }>()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { data: customer, isLoading: customerLoading } = useQuery({
    queryKey: ['customer', customerId],
    queryFn: () => customersApi.getById(customerId!).then((r) => r.data.data),
    enabled: !!customerId,
  })

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<ContactFormValues>({
    defaultValues: { type: 'email', value: '', isPrimary: false },
  })

  const selectedType = watch('type')

  if (customerLoading) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }
  if (!customer || !customerId) {
    return <div className="py-12 text-center text-gray-500">Customer not found</div>
  }

  const onSubmit = async (values: ContactFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await contactsApi.create({
        customerId,
        type: values.type,
        value: values.value,
        isPrimary: values.isPrimary,
      })
      navigate(`/customers/${customerId}/contacts`)
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create contact'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to={`/customers/${customerId}/contacts`} className="text-sm text-brand-600">&larr; Back to Contacts</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Add Contact</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">
          For {customer.firstName} {customer.lastName}
        </p>
      </div>
      <Card>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            {error && (
              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/50 dark:text-red-200">
                {error}
              </div>
            )}

            <div className="grid gap-4 md:grid-cols-2">
              <Select
                label="Type"
                options={typeOptions}
                error={errors.type?.message}
                {...register('type', { required: 'Type is required' })}
              />
              <Input
                label="Value"
                type={selectedType === 'email' ? 'email' : 'text'}
                placeholder={typePlaceholders[selectedType]}
                error={errors.value?.message}
                {...register('value', {
                  required: 'Value is required',
                  ...(selectedType === 'email'
                    ? { pattern: { value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, message: 'Invalid email' } }
                    : {}),
                })}
              />
            </div>

            <label className="flex items-center gap-2 text-sm text-gray-700 dark:text-gray-300">
              <input
                type="checkbox"
                className="h-4 w-4 rounded border-gray-300 text-brand-600 focus:ring-brand-500"
                {...register('isPrimary')}
              />
              Set as primary contact
            </label>

            <div className="flex items-center gap-3 pt-2">
              <Button type="submit" loading={submitting}>
                Create Contact
              </Button>
              <Link to={`/customers/${customerId}/contacts`}>
                <Button type="button" variant="outline">
                  Cancel
                </Button>
              </Link>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
