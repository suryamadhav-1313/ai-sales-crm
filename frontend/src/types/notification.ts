export interface Notification {
  id: string
  type: NotificationType
  title: string
  message: string
  isRead: boolean
  link?: string
  userId: string
  workspaceId: string
  createdAt: string
}

export type NotificationType =
  | 'deal_won'
  | 'deal_lost'
  | 'task_assigned'
  | 'meeting_invitation'
  | 'mention'
  | 'lead_assigned'
  | 'system'
