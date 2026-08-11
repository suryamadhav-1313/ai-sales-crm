export interface Activity {
  id: string
  type: ActivityType
  description: string
  metadata?: Record<string, unknown>
  actorId: string
  actorName: string
  actorAvatar?: string
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead' | 'task' | 'meeting'
  relatedToId?: string
  workspaceId: string
  createdAt: string
}

export type ActivityType =
  | 'note_created'
  | 'note_updated'
  | 'task_created'
  | 'task_completed'
  | 'meeting_created'
  | 'meeting_completed'
  | 'deal_stage_changed'
  | 'deal_won'
  | 'deal_lost'
  | 'email_sent'
  | 'email_received'
  | 'customer_created'
  | 'customer_updated'
  | 'lead_status_changed'
  | 'call_logged'
