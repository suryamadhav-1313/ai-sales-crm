import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { authApi } from '@/api/auth'
import { Button, Card, CardContent, Input, Spinner } from '@/components/ui'
import { useAuth } from '@/hooks/useAuth'
import { getErrorMessage } from '@/lib/utils'
import type { UpdateProfileRequest } from '@/types'

interface ProfileFormValues {
  firstName: string
  lastName: string
}

export function ProfileSettingsPage() {
  const { user, updateUser } = useAuth()
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ProfileFormValues>({
    defaultValues: {
      firstName: user?.firstName || '',
      lastName: user?.lastName || '',
    },
  })

  if (!user) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }

  const onSubmit = async (values: ProfileFormValues) => {
    setSubmitting(true)
    setError('')
    setSuccess('')
    try {
      const payload: UpdateProfileRequest = {
        firstName: values.firstName,
        lastName: values.lastName,
      }
      const res = await authApi.updateProfile(payload)
      updateUser(res.data.data)
      setSuccess('Profile updated successfully')
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to update profile'))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/settings" className="text-sm text-brand-600">&larr; Back to Settings</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Profile</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Update your personal information</p>
      </div>
      <Card>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            {error && (
              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/50 dark:text-red-200">
                {error}
              </div>
            )}
            {success && (
              <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700 dark:bg-green-900/50 dark:text-green-200">
                {success}
              </div>
            )}

            <div className="grid gap-4 md:grid-cols-2">
              <Input
                label="First Name"
                placeholder="Jane"
                error={errors.firstName?.message}
                {...register('firstName', { required: 'First name is required' })}
              />
              <Input
                label="Last Name"
                placeholder="Doe"
                error={errors.lastName?.message}
                {...register('lastName', { required: 'Last name is required' })}
              />
            </div>

            <div className="flex items-center gap-3 pt-2">
              <Button type="submit" loading={submitting}>
                Save Changes
              </Button>
              <Link to="/settings">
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
