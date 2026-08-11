import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { authApi } from '@/api/auth'
import { Button, Card, CardContent, Input } from '@/components/ui'
import { getErrorMessage } from '@/lib/utils'

interface SecurityFormValues {
  currentPassword: string
  password: string
  passwordConfirmation: string
}

export function SecuritySettingsPage() {
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const {
    register,
    handleSubmit,
    getValues,
    reset,
    formState: { errors },
  } = useForm<SecurityFormValues>({
    defaultValues: {
      currentPassword: '',
      password: '',
      passwordConfirmation: '',
    },
  })

  const onSubmit = async (values: SecurityFormValues) => {
    setSubmitting(true)
    setError('')
    setSuccess('')
    try {
      await authApi.updatePassword({
        currentPassword: values.currentPassword,
        password: values.password,
        passwordConfirmation: values.passwordConfirmation,
      })
      reset()
      setSuccess('Password updated successfully')
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to update password'))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/settings" className="text-sm text-brand-600">&larr; Back to Settings</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Security</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Update your password and security settings</p>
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

            <Input
              label="Current Password"
              type="password"
              autoComplete="current-password"
              error={errors.currentPassword?.message}
              {...register('currentPassword', { required: 'Current password is required' })}
            />

            <Input
              label="New Password"
              type="password"
              autoComplete="new-password"
              error={errors.password?.message}
              {...register('password', {
                required: 'New password is required',
                minLength: { value: 8, message: 'Password must be at least 8 characters' },
              })}
            />

            <Input
              label="Confirm New Password"
              type="password"
              autoComplete="new-password"
              error={errors.passwordConfirmation?.message}
              {...register('passwordConfirmation', {
                required: 'Please confirm your new password',
                validate: (value) =>
                  value === getValues('password') ? true : 'Passwords do not match',
              })}
            />

            <div className="flex items-center gap-3 pt-2">
              <Button type="submit" loading={submitting}>
                Update Password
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
