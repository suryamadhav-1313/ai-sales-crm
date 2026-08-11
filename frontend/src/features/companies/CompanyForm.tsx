import { useForm } from 'react-hook-form'
import { Link } from 'react-router-dom'
import { Button, CardContent, Input } from '@/components/ui'
import type { Company, CreateCompanyRequest } from '@/types'

export interface CompanyFormValues {
  name: string
  domain: string
  industry: string
  size: string
  website: string
  phone: string
  email: string
  address: string
  city: string
  state: string
  country: string
  zipCode: string
  notes: string
  tags: string
}

const emptyValues: CompanyFormValues = {
  name: '',
  domain: '',
  industry: '',
  size: '',
  website: '',
  phone: '',
  email: '',
  address: '',
  city: '',
  state: '',
  country: '',
  zipCode: '',
  notes: '',
  tags: '',
}

export function toCompanyFormValues(company: Company): CompanyFormValues {
  return {
    name: company.name,
    domain: company.domain || '',
    industry: company.industry || '',
    size: company.size || '',
    website: company.website || '',
    phone: company.phone || '',
    email: company.email || '',
    address: company.address || '',
    city: company.city || '',
    state: company.state || '',
    country: company.country || '',
    zipCode: company.zipCode || '',
    notes: company.notes || '',
    tags: (Array.isArray(company.tags) ? company.tags : []).join(', '),
  }
}

export function toCompanyRequest(values: CompanyFormValues): CreateCompanyRequest {
  const tags = values.tags
    .split(',')
    .map((tag) => tag.trim())
    .filter(Boolean)
  return {
    name: values.name,
    domain: values.domain || undefined,
    industry: values.industry || undefined,
    size: values.size || undefined,
    website: values.website || undefined,
    phone: values.phone || undefined,
    email: values.email || undefined,
    address: values.address || undefined,
    city: values.city || undefined,
    state: values.state || undefined,
    country: values.country || undefined,
    zipCode: values.zipCode || undefined,
    notes: values.notes || undefined,
    tags: tags.length > 0 ? tags : undefined,
  }
}

interface CompanyFormProps {
  initialValues?: CompanyFormValues
  submitting: boolean
  error?: string
  submitLabel: string
  onSubmit: (values: CompanyFormValues) => void
  backTo: string
}

export function CompanyForm({ initialValues, submitting, error, submitLabel, onSubmit, backTo }: CompanyFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<CompanyFormValues>({ defaultValues: initialValues || emptyValues })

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
            label="Company Name"
            placeholder="Acme Corp"
            error={errors.name?.message}
            {...register('name', { required: 'Company name is required' })}
          />
          <Input
            label="Domain"
            placeholder="acme.com"
            error={errors.domain?.message}
            {...register('domain')}
          />
          <Input
            label="Industry"
            placeholder="Technology"
            error={errors.industry?.message}
            {...register('industry')}
          />
          <Input
            label="Company Size"
            placeholder="e.g. 50-100"
            error={errors.size?.message}
            {...register('size')}
          />
          <Input
            label="Website"
            type="url"
            placeholder="https://acme.com"
            error={errors.website?.message}
            {...register('website')}
          />
          <Input
            label="Phone"
            type="tel"
            placeholder="+1 555 000 0000"
            error={errors.phone?.message}
            {...register('phone')}
          />
          <Input
            label="Email"
            type="email"
            placeholder="contact@acme.com"
            error={errors.email?.message}
            {...register('email', {
              pattern: { value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, message: 'Invalid email' },
            })}
          />
          <Input
            label="Address"
            placeholder="123 Main St"
            error={errors.address?.message}
            {...register('address')}
          />
          <Input
            label="City"
            placeholder="San Francisco"
            error={errors.city?.message}
            {...register('city')}
          />
          <Input
            label="State"
            placeholder="CA"
            error={errors.state?.message}
            {...register('state')}
          />
          <Input
            label="Country"
            placeholder="USA"
            error={errors.country?.message}
            {...register('country')}
          />
          <Input
            label="Zip Code"
            placeholder="94105"
            error={errors.zipCode?.message}
            {...register('zipCode')}
          />
        </div>

        <Input
          label="Notes"
          placeholder="Additional notes about this company"
          error={errors.notes?.message}
          {...register('notes')}
        />
        <Input
          label="Tags"
          placeholder="enterprise, saas, partner"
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
