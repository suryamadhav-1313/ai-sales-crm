import type { Customer } from './customer'

export interface Contact {
  id: string
  customerId: string
  customer?: Customer
  type: 'email' | 'phone' | 'mobile' | 'linkedin' | 'twitter' | 'other'
  value: string
  isPrimary: boolean
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export interface CreateContactRequest {
  customerId: string
  type: 'email' | 'phone' | 'mobile' | 'linkedin' | 'twitter' | 'other'
  value: string
  isPrimary?: boolean
}

export type UpdateContactRequest = Partial<CreateContactRequest>
