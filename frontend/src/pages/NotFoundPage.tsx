import { Link } from 'react-router-dom'
import { Button } from '@/components/ui'

export function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-50 p-8 dark:bg-gray-950">
      <h1 className="text-6xl font-bold text-brand-600 dark:text-brand-400">404</h1>
      <p className="mt-4 text-xl font-semibold text-gray-900 dark:text-white">Page not found</p>
      <p className="mt-2 text-gray-500 dark:text-gray-400">The page you're looking for doesn't exist.</p>
      <Link to="/dashboard" className="mt-6">
        <Button>Go to Dashboard</Button>
      </Link>
    </div>
  )
}
