import { Card, CardContent } from '@/components/ui'

export function SettingsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Settings</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Manage your account and workspace settings</p>
      </div>
      <div className="grid gap-6 md:grid-cols-2">
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Profile</h3><p className="text-gray-500 dark:text-gray-400">Update your personal information and preferences.</p></CardContent></Card>
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Workspace</h3><p className="text-gray-500 dark:text-gray-400">Manage your workspace settings and team members.</p></CardContent></Card>
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Notifications</h3><p className="text-gray-500 dark:text-gray-400">Configure your notification preferences.</p></CardContent></Card>
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Security</h3><p className="text-gray-500 dark:text-gray-400">Update your password and security settings.</p></CardContent></Card>
      </div>
    </div>
  )
}
