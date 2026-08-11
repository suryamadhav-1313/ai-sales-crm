export interface Email {
  id: string
  subject: string
  body: string
  from: string
  to: string[]
  cc?: string[]
  bcc?: string[]
  direction: 'sent' | 'received'
  status: 'draft' | 'sent' | 'failed'
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead'
  relatedToId?: string
  sentAt?: string
  openedAt?: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export interface SendEmailRequest {
  to: string[]
  subject: string
  body: string
  cc?: string[]
  bcc?: string[]
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead'
  relatedToId?: string
}
