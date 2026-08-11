export interface Task {
  id: string
  title: string
  description?: string
  status: TaskStatus
  priority: TaskPriority
  dueDate?: string
  completedAt?: string
  assignedToId: string
  assignedToName: string
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead'
  relatedToId?: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export type TaskStatus = 'pending' | 'in_progress' | 'completed' | 'cancelled'

export type TaskPriority = 'low' | 'medium' | 'high' | 'urgent'

export interface CreateTaskRequest {
  title: string
  description?: string
  priority?: TaskPriority
  dueDate?: string
  assignedToId: string
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead'
  relatedToId?: string
}

export type UpdateTaskRequest = Partial<CreateTaskRequest> & {
  status?: TaskStatus
}
