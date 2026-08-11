export interface Customer {
  id: string
  firstName: string
  lastName: string
  email: string
  phone?: string
  mobile?: string
  jobTitle?: string
  companyId?: string
  companyName?: string
  avatar?: string
  tags: string[]
  source?: string
  notes?: string
  assignedToId?: string
  assignedToName?: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export interface CreateCustomerRequest {
  firstName: string
  lastName: string
  email: string
  phone?: string
  mobile?: string
  jobTitle?: string
  companyId?: string
  tags?: string[]
  source?: string
  notes?: string
  assignedToId?: string
}

export type UpdateCustomerRequest = Partial<CreateCustomerRequest>
