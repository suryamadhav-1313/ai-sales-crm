import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { contactsApi } from '@/api/contacts'
import { Card, Table, Button } from '@/components/ui'
import type { Contact } from '@/types'

export function ContactListPage() {
  const { customerId } = useParams<{ customerId?: string }>()
  const { data: contacts, isLoading } = useQuery({
    queryKey: ['contacts', customerId],
    queryFn: () => (customerId ? contactsApi.getByCustomer(customerId) : contactsApi.list()).then((r) => r.data.data),
    enabled: !!customerId,
  })

  const data = Array.isArray(contacts) ? contacts : (contacts as { data?: Contact[] })?.data || []

  const columns = [
    { key: 'type', label: 'Type', render: (item: Contact) => <span className="capitalize">{item.type}</span> },
    { key: 'value', label: 'Value' },
    { key: 'isPrimary', label: 'Primary', render: (item: Contact) => item.isPrimary ? <span className="text-green-600 font-medium">Yes</span> : 'No' },
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Contacts</h1>
        {customerId && <Link to={`/customers/${customerId}/contacts/new`}><Button size="sm">Add Contact</Button></Link>}
      </div>
      <Card>
        <Table columns={columns} data={data as Contact[]} keyExtractor={(item) => item.id} loading={isLoading} emptyMessage="No contacts found" />
      </Card>
    </div>
  )
}
