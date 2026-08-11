import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { useQuery } from '@tanstack/react-query'
import { tasksApi } from '@/api/tasks'
import { usersApi } from '@/api/users'
import { Button, Card, CardContent, Input, Select, Spinner } from '@/components/ui'
import { useAuth } from '@/hooks/useAuth'
import { getErrorMessage } from '@/lib/utils'
import type { TaskPriority, TaskRelatedToType } from './types'

interface TaskFormValues {
  title: string
  description: string
  priority: TaskPriority
  dueDate: string
  assignedToId: string
  relatedToType: '' | TaskRelatedToType
  relatedToId: string
}

const priorityOptions: { label: string; value: TaskPriority }[] = [
  { label: 'Low', value: 'low' },
  { label: 'Medium', value: 'medium' },
  { label: 'High', value: 'high' },
  { label: 'Urgent', value: 'urgent' },
]

const relatedToOptions: { label: string; value: TaskRelatedToType }[] = [
  { label: 'Customer', value: 'customer' },
  { label: 'Deal', value: 'deal' },
  { label: 'Company', value: 'company' },
  { label: 'Lead', value: 'lead' },
]

export function TaskCreatePage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { data: users, isLoading: usersLoading } = useQuery({
    queryKey: ['users'],
    queryFn: () => usersApi.list({ perPage: 100 }).then((r) => r.data.data),
  })

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<TaskFormValues>({
    defaultValues: {
      title: '',
      description: '',
      priority: 'medium',
      dueDate: '',
      assignedToId: user?.id || '',
      relatedToType: '',
      relatedToId: '',
    },
  })

  const relatedToType = watch('relatedToType')

  if (usersLoading) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }

  const assigneeOptions = (users || []).map((u) => ({
    label: `${u.firstName} ${u.lastName}`.trim() || u.email,
    value: u.id,
  }))

  const onSubmit = async (values: TaskFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await tasksApi.create({
        title: values.title,
        description: values.description || undefined,
        priority: values.priority,
        dueDate: values.dueDate || undefined,
        assignedToId: values.assignedToId,
        relatedToType: values.relatedToType || undefined,
        relatedToId: values.relatedToType ? values.relatedToId || undefined : undefined,
      })
      navigate('/tasks')
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create task'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/tasks" className="text-sm text-brand-600">&larr; Back to Tasks</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Add Task</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Create a new task or to-do</p>
      </div>
      <Card>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            {error && (
              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/50 dark:text-red-200">
                {error}
              </div>
            )}

            <div className="grid gap-4 md:grid-cols-2">
              <Input
                label="Title"
                placeholder="Follow up with customer"
                error={errors.title?.message}
                {...register('title', { required: 'Title is required' })}
              />
              <Select
                label="Priority"
                options={priorityOptions}
                error={errors.priority?.message}
                {...register('priority')}
              />
              <Select
                label="Assigned To"
                options={assigneeOptions}
                error={errors.assignedToId?.message}
                {...register('assignedToId', { required: 'Assignee is required' })}
              />
              <Input
                label="Due Date"
                type="date"
                error={errors.dueDate?.message}
                {...register('dueDate')}
              />
            </div>

            <Input
              label="Description"
              placeholder="Details about this task"
              error={errors.description?.message}
              {...register('description')}
            />

            <div className="grid gap-4 md:grid-cols-2">
              <Select
                label="Related To"
                options={relatedToOptions}
                placeholder="None"
                error={errors.relatedToType?.message}
                {...register('relatedToType')}
              />
              {relatedToType && (
                <Input
                  label={`${relatedToType[0].toUpperCase()}${relatedToType.slice(1)} ID`}
                  placeholder="Entity id"
                  error={errors.relatedToId?.message}
                  {...register('relatedToId', { required: 'Related entity id is required' })}
                />
              )}
            </div>

            <div className="flex items-center gap-3 pt-2">
              <Button type="submit" loading={submitting}>
                Create Task
              </Button>
              <Link to="/tasks">
                <Button type="button" variant="outline">
                  Cancel
                </Button>
              </Link>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
