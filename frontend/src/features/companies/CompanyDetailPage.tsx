import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { companiesApi } from '@/api/companies'
import { Card, CardContent, Button, Badge, Spinner } from '@/components/ui'
import { formatDate } from '@/lib/utils'

export function CompanyDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { data: company, isLoading } = useQuery({
    queryKey: ['company', id],
    queryFn: () => companiesApi.getById(id!).then((r) => r.data.data),
    enabled: !!id,
  })

  if (isLoading) return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  if (!company) return <div className="text-center py-12 text-gray-500">Company not found</div>

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/companies" className="text-sm text-brand-600">&larr; Back to Companies</Link>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">{company.name}</h1>
        </div>
        <Link to={`/companies/${id}/edit`}><Button variant="outline">Edit</Button></Link>
      </div>
      <div className="grid gap-6 md:grid-cols-2">
        <Card><CardContent><h3 className="mb-4 text-lg font-semibold">Company Details</h3><dl className="space-y-3">
          {company.industry && <div><dt className="text-sm text-gray-500">Industry</dt><dd className="text-gray-900 dark:text-white">{company.industry}</dd></div>}
          {company.website && <div><dt className="text-sm text-gray-500">Website</dt><dd className="text-gray-900 dark:text-white">{company.website}</dd></div>}
          {company.email && <div><dt className="text-sm text-gray-500">Email</dt><dd className="text-gray-900 dark:text-white">{company.email}</dd></div>}
          {company.phone && <div><dt className="text-sm text-gray-500">Phone</dt><dd className="text-gray-900 dark:text-white">{company.phone}</dd></div>}
          {company.size && <div><dt className="text-sm text-gray-500">Company Size</dt><dd className="text-gray-900 dark:text-white">{company.size}</dd></div>}
        </dl></CardContent></Card>
        <Card><CardContent><h3 className="mb-4 text-lg font-semibold">Address</h3><dl className="space-y-3">
          {company.address && <div><dt className="text-sm text-gray-500">Address</dt><dd className="text-gray-900 dark:text-white">{company.address}</dd></div>}
          {company.city && <div><dt className="text-sm text-gray-500">City</dt><dd className="text-gray-900 dark:text-white">{company.city}</dd></div>}
          {company.state && <div><dt className="text-sm text-gray-500">State</dt><dd className="text-gray-900 dark:text-white">{company.state}</dd></div>}
          {company.country && <div><dt className="text-sm text-gray-500">Country</dt><dd className="text-gray-900 dark:text-white">{company.country}</dd></div>}
          {(Array.isArray(company.tags) ? company.tags : []).length > 0 && <div><dt className="text-sm text-gray-500">Tags</dt><dd className="mt-1 flex flex-wrap gap-1">{(Array.isArray(company.tags) ? company.tags : []).map(t => <Badge key={t}>{t}</Badge>)}</dd></div>}
          <div><dt className="text-sm text-gray-500">Created</dt><dd className="text-gray-900 dark:text-white">{formatDate(company.createdAt)}</dd></div>
        </dl></CardContent></Card>
      </div>
    </div>
  )
}
