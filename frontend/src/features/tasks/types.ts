import type { Task } from '@/types'

export type TaskPriority = Task['priority']

export type TaskRelatedToType = NonNullable<Task['relatedToType']>
