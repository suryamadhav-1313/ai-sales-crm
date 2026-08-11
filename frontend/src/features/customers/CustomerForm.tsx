import { useForm } from 'react-hook-form'
import { Link } from 'react-router-dom'
import { Button, CardContent, Input } from '@/components/ui'
import type { CreateCustomerRequest, Customer } from '@/types'

export interface CustomerFormValues {
  firstName: string
  lastName: string
  email: string
  phone: string
  mobile: string
  jobTitle: string
  source: string
  notes: string
}

const emptyValues: CustomerFormValues = {
  firstName: '',
  lastName: '',
  email: '',
  phone: '',
  mobile: '',
  jobTitle: '',
  source: '',
  notes: '',
}

export function toCustomerFormValues(customer: Customer): CustomerFormValues {
  return {
    firstName: customer.firstName,
    lastName: customer.lastName,
    email: customer.email,
    phone: customer.phone || '',
    mobile: customer.mobile || '',
    jobTitle: customer.jobTitle || '',
    source: customer.source || '',
    notes: customer.notes || '',
  }
}

export function toCustomerRequest(values: CustomerFormValues): CreateCustomerRequest {
  return {
    firstName: values.firstName,
    lastName: values.lastName,
    email: values.email,
    phone: values.phone || undefined,
    mobile: values.mobile || undefined,
    jobTitle: values.jobTitle || undefined,
    source: values.source || undefined,
    notes: values.notes || undefined,
  }
}

interface CustomerFormProps {
  initialValues?: CustomerFormValues
  submitting: boolean
  error?: string
  submitLabel: string
  onSubmit: (values: CustomerFormValues) => void
  backTo: string
}

export function CustomerForm({ initialValues, submitting, error, submitLabel, onSubmit, backTo }: CustomerFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<CustomerFormValues>({ defaultValues: initialValues || emptyValues })

  return (
    <CardContent>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        {error && (
          <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/50 dark:text-red-200">
            {error}
          </div>
        )}

        <div className="grid gap-4 md:grid-cols-2">
          <Input
            label="First Name"
            placeholder="Jane"
            error={errors.firstName?.message}
            {...register('firstName', { required: 'First name is required' })}
          />
          <Input
            label="Last Name"
            placeholder="Doe"
            error={errors.lastName?.message}
            {...register('lastName', { required: 'Last name is required' })}
          />
          <Input
            label="Email"
            type="email"
            placeholder="jane.doe@example.com"
            error={errors.email?.message}
            {...register('email', {
              required: 'Email is required',
              pattern: { value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, message: 'Invalid email' },
            })}
          />
          <Input
            label="Phone"
            type="tel"
            placeholder="+1 555 000 0000"
            error={errors.phone?.message}
            {...register('phone')}
          />
          <Input
            label="Mobile"
            type="tel"
            placeholder="+1 555 000 0000"
            error={errors.mobile?.message}
            {...register('mobile')}
          />
          <Input
            label="Job Title"
            placeholder="Sales Manager"
            error={errors.jobTitle?.message}
            {...register('jobTitle')}
          />
          <Input
            label="Source"
            placeholder="Referral"
            error={errors.source?.message}
            {...register('source')}
          />
        </div>

        <Input
          label="Notes"
          placeholder="Additional notes about this customer"
          error={errors.notes?.message}
          {...register('notes')}
        />

        <div className="flex items-center gap-3 pt-2">
          <Button type="submit" loading={submitting}>
            {submitLabel}
          </Button>
          <Link to={backTo}>
            <Button type="button" variant="outline">
              Cancel
            </Button>
          </Link>
        </div>
      </form>
    </CardContent>
  )
}
