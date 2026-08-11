import { Outlet, Link } from 'react-router-dom'
import { APP_NAME } from '@/lib/constants'

export function AuthLayout() {
  return (
    <div className="flex min-h-screen bg-gray-50 dark:bg-gray-950">
      <div className="flex flex-1 flex-col justify-center px-4 py-12 sm:px-6 lg:flex-none lg:px-20 xl:px-24">
        <div className="mx-auto w-full max-w-sm lg:w-96">
          <div className="mb-10">
            <Link to="/" className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-600 text-white font-bold">
                CRM
              </div>
              <span className="text-2xl font-bold text-gray-900 dark:text-white">{APP_NAME}</span>
            </Link>
          </div>
          <Outlet />
        </div>
      </div>
      <div className="relative hidden flex-1 lg:block">
        <div className="absolute inset-0 bg-gradient-to-br from-brand-600 to-brand-900" />
        <div className="absolute inset-0 flex items-center justify-center p-12">
          <div className="max-w-lg text-center text-white">
            <h2 className="mb-4 text-3xl font-bold">AI-Powered Sales CRM</h2>
            <p className="text-lg text-brand-100">
              Close more deals with intelligent lead scoring, email generation, and follow-up suggestions powered by AI.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
