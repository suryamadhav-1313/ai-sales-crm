export interface Lead {
  id: string
  name: string
  email: string
  phone?: string
  companyName?: string
  jobTitle?: string
  source: string
  status: LeadStatus
  score: number
  assignedToId?: string
  assignedToName?: string
  notes?: string
  tags: string[]
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export type LeadStatus =
  | 'new'
  | 'contacted'
  | 'qualified'
  | 'proposal'
  | 'negotiation'
  | 'won'
  | 'lost'

export interface CreateLeadRequest {
  name: string
  email: string
  phone?: string
  companyName?: string
  jobTitle?: string
  source: string
  assignedToId?: string
  notes?: string
  tags?: string[]
}

export type UpdateLeadRequest = Partial<CreateLeadRequest>
