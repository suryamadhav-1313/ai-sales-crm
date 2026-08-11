export interface Company {
  id: string
  name: string
  domain?: string
  logo?: string
  industry?: string
  size?: string
  website?: string
  phone?: string
  email?: string
  address?: string
  city?: string
  state?: string
  country?: string
  zipCode?: string
  notes?: string
  tags: string[]
  assignedToId?: string
  assignedToName?: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export interface CreateCompanyRequest {
  name: string
  domain?: string
  industry?: string
  size?: string
  website?: string
  phone?: string
  email?: string
  address?: string
  city?: string
  state?: string
  country?: string
  zipCode?: string
  notes?: string
  tags?: string[]
  assignedToId?: string
}

export type UpdateCompanyRequest = Partial<CreateCompanyRequest>
