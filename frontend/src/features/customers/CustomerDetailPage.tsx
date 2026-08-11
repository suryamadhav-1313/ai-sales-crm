import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { customersApi } from '@/api/customers'
import { Card, CardContent, Button, Badge, Spinner } from '@/components/ui'
import { formatDate } from '@/lib/utils'

export function CustomerDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { data: customer, isLoading } = useQuery({
    queryKey: ['customer', id],
    queryFn: () => customersApi.getById(id!).then((r) => r.data.data),
    enabled: !!id,
  })

  if (isLoading) return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  if (!customer) return <div className="text-center py-12 text-gray-500">Customer not found</div>

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/customers" className="text-sm text-brand-600 hover:text-brand-500 dark:text-brand-400">&larr; Back to Customers</Link>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">{customer.firstName} {customer.lastName}</h1>
        </div>
        <Link to={`/customers/${id}/edit`}>
          <Button variant="outline">Edit</Button>
        </Link>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardContent>
            <h3 className="mb-4 text-lg font-semibold">Contact Information</h3>
            <dl className="space-y-3">
              <div><dt className="text-sm text-gray-500">Email</dt><dd className="text-gray-900 dark:text-white">{customer.email}</dd></div>
              {customer.phone && <div><dt className="text-sm text-gray-500">Phone</dt><dd className="text-gray-900 dark:text-white">{customer.phone}</dd></div>}
              {customer.mobile && <div><dt className="text-sm text-gray-500">Mobile</dt><dd className="text-gray-900 dark:text-white">{customer.mobile}</dd></div>}
              {customer.jobTitle && <div><dt className="text-sm text-gray-500">Job Title</dt><dd className="text-gray-900 dark:text-white">{customer.jobTitle}</dd></div>}
              {customer.companyName && <div><dt className="text-sm text-gray-500">Company</dt><dd className="text-gray-900 dark:text-white">{customer.companyName}</dd></div>}
            </dl>
          </CardContent>
        </Card>

        <Card>
          <CardContent>
            <h3 className="mb-4 text-lg font-semibold">Details</h3>
            <dl className="space-y-3">
              <div><dt className="text-sm text-gray-500">Source</dt><dd className="text-gray-900 dark:text-white capitalize">{customer.source || '-'}</dd></div>
              <div><dt className="text-sm text-gray-500">Created</dt><dd className="text-gray-900 dark:text-white">{formatDate(customer.createdAt)}</dd></div>
              <div><dt className="text-sm text-gray-500">Last Updated</dt><dd className="text-gray-900 dark:text-white">{formatDate(customer.updatedAt)}</dd></div>
              {(Array.isArray(customer.tags) ? customer.tags : []).length > 0 && (
                <div><dt className="text-sm text-gray-500">Tags</dt><dd className="mt-1 flex flex-wrap gap-1">{(Array.isArray(customer.tags) ? customer.tags : []).map((t) => <Badge key={t}>{t}</Badge>)}</dd></div>
              )}
            </dl>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
