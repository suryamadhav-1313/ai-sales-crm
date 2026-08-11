import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { meetingsApi } from '@/api/meetings'
import { Button, Card, CardContent, Input, Select } from '@/components/ui'
import { useAuth } from '@/hooks/useAuth'
import { getErrorMessage } from '@/lib/utils'
import type { MeetingType } from './types'

interface MeetingFormValues {
  title: string
  type: MeetingType
  startTime: string
  endTime: string
  location: string
  meetingLink: string
  description: string
}

const typeOptions: { label: string; value: MeetingType }[] = [
  { label: 'Call', value: 'call' },
  { label: 'Video', value: 'video' },
  { label: 'In Person', value: 'in_person' },
  { label: 'Demo', value: 'demo' },
]

export function MeetingCreatePage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const {
    register,
    handleSubmit,
    getValues,
    formState: { errors },
  } = useForm<MeetingFormValues>({
    defaultValues: {
      title: '',
      type: 'call',
      startTime: '',
      endTime: '',
      location: '',
      meetingLink: '',
      description: '',
    },
  })

  const onSubmit = async (values: MeetingFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await meetingsApi.create({
        title: values.title,
        type: values.type,
        startTime: values.startTime,
        endTime: values.endTime,
        location: values.location || undefined,
        meetingLink: values.meetingLink || undefined,
        description: values.description || undefined,
        attendeeIds: user?.id ? [user.id] : [],
      })
      navigate('/meetings')
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create meeting'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/meetings" className="text-sm text-brand-600">&larr; Back to Meetings</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Schedule Meeting</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Create a new meeting</p>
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
                placeholder="Intro call with Acme"
                error={errors.title?.message}
                {...register('title', { required: 'Title is required' })}
              />
              <Select
                label="Type"
                options={typeOptions}
                error={errors.type?.message}
                {...register('type')}
              />
              <Input
                label="Start Time"
                type="datetime-local"
                error={errors.startTime?.message}
                {...register('startTime', { required: 'Start time is required' })}
              />
              <Input
                label="End Time"
                type="datetime-local"
                error={errors.endTime?.message}
                {...register('endTime', {
                  required: 'End time is required',
                  validate: (value) =>
                    !value || !getValues('startTime') || value > getValues('startTime') ? true : 'End time must be after start time',
                })}
              />
              <Input
                label="Location"
                placeholder="Office / Virtual"
                error={errors.location?.message}
                {...register('location')}
              />
              <Input
                label="Meeting Link"
                type="url"
                placeholder="https://meet.example.com/abc"
                error={errors.meetingLink?.message}
                {...register('meetingLink')}
              />
            </div>

            <Input
              label="Description"
              placeholder="Meeting agenda or description"
              error={errors.description?.message}
              {...register('description')}
            />

            <div className="flex items-center gap-3 pt-2">
              <Button type="submit" loading={submitting}>
                Create Meeting
              </Button>
              <Link to="/meetings">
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
