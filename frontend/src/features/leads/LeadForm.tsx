import { useForm } from 'react-hook-form'
import { Link } from 'react-router-dom'
import { Button, CardContent, Input, Select } from '@/components/ui'
import { LEAD_SOURCES } from '@/lib/constants'
import type { CreateLeadRequest, Lead } from '@/types'

export interface LeadFormValues {
  name: string
  email: string
  phone: string
  companyName: string
  jobTitle: string
  source: string
  notes: string
  tags: string
}

const sourceOptions = LEAD_SOURCES.map((source) => ({ label: source, value: source }))

const emptyValues: LeadFormValues = {
  name: '',
  email: '',
  phone: '',
  companyName: '',
  jobTitle: '',
  source: 'Website',
  notes: '',
  tags: '',
}

export function toLeadFormValues(lead: Lead): LeadFormValues {
  return {
    name: lead.name,
    email: lead.email,
    phone: lead.phone || '',
    companyName: lead.companyName || '',
    jobTitle: lead.jobTitle || '',
    source: lead.source,
    notes: lead.notes || '',
    tags: (Array.isArray(lead.tags) ? lead.tags : []).join(', '),
  }
}

export function toLeadRequest(values: LeadFormValues): CreateLeadRequest {
  const tags = values.tags
    .split(',')
    .map((tag) => tag.trim())
    .filter(Boolean)
  return {
    name: values.name,
    email: values.email,
    phone: values.phone || undefined,
    companyName: values.companyName || undefined,
    jobTitle: values.jobTitle || undefined,
    source: values.source,
    notes: values.notes || undefined,
    tags: tags.length > 0 ? tags : undefined,
  }
}

interface LeadFormProps {
  initialValues?: LeadFormValues
  submitting: boolean
  error?: string
  submitLabel: string
  onSubmit: (values: LeadFormValues) => void
  backTo: string
}

export function LeadForm({ initialValues, submitting, error, submitLabel, onSubmit, backTo }: LeadFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LeadFormValues>({ defaultValues: initialValues || emptyValues })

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
            label="Lead Name"
            placeholder="Jane Doe"
            error={errors.name?.message}
            {...register('name', { required: 'Name is required' })}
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
            label="Company"
            placeholder="Acme Corp"
            error={errors.companyName?.message}
            {...register('companyName')}
          />
          <Input
            label="Job Title"
            placeholder="Sales Manager"
            error={errors.jobTitle?.message}
            {...register('jobTitle')}
          />
          <Select
            label="Source"
            options={sourceOptions}
            error={errors.source?.message}
            {...register('source', { required: 'Source is required' })}
          />
        </div>

        <Input
          label="Notes"
          placeholder="Additional notes about this lead"
          error={errors.notes?.message}
          {...register('notes')}
        />
        <Input
          label="Tags"
          placeholder="hot, enterprise, demo"
          helperText="Comma-separated tags"
          error={errors.tags?.message}
          {...register('tags')}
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
