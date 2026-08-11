import { createBrowserRouter, Navigate } from 'react-router-dom'
import { AuthLayout } from '@/components/layout'
import { DashboardLayout } from '@/components/layout'
import { ProtectedRoute } from '@/components/guards/ProtectedRoute'
import { LoginPage } from '@/features/auth/LoginPage'
import { RegisterPage } from '@/features/auth/RegisterPage'
import { ForgotPasswordPage } from '@/features/auth/ForgotPasswordPage'
import { DashboardPage } from '@/features/dashboard/DashboardPage'
import { CustomerListPage } from '@/features/customers/CustomerListPage'
import { CustomerCreatePage } from '@/features/customers/CustomerCreatePage'
import { CustomerEditPage } from '@/features/customers/CustomerEditPage'
import { CustomerDetailPage } from '@/features/customers/CustomerDetailPage'
import { CompanyListPage } from '@/features/companies/CompanyListPage'
import { CompanyCreatePage } from '@/features/companies/CompanyCreatePage'
import { CompanyEditPage } from '@/features/companies/CompanyEditPage'
import { CompanyDetailPage } from '@/features/companies/CompanyDetailPage'
import { ContactListPage } from '@/features/contacts/ContactListPage'
import { ContactCreatePage } from '@/features/contacts/ContactCreatePage'
import { LeadListPage } from '@/features/leads/LeadListPage'
import { LeadCreatePage } from '@/features/leads/LeadCreatePage'
import { LeadEditPage } from '@/features/leads/LeadEditPage'
import { LeadDetailPage } from '@/features/leads/LeadDetailPage'
import { PipelinePage } from '@/features/pipeline/PipelinePage'
import { TaskListPage } from '@/features/tasks/TaskListPage'
import { TaskCreatePage } from '@/features/tasks/TaskCreatePage'
import { MeetingListPage } from '@/features/meetings/MeetingListPage'
import { MeetingCreatePage } from '@/features/meetings/MeetingCreatePage'
import { DealCreatePage } from '@/features/deals/DealCreatePage'
import { EmailHistoryPage } from '@/features/emails/EmailHistoryPage'
import { AIIndexPage } from '@/features/ai/AIIndexPage'
import { EmailGeneratorPage } from '@/features/ai/EmailGeneratorPage'
import { LeadScoringPage } from '@/features/ai/LeadScoringPage'
import { FollowUpSuggestionsPage } from '@/features/ai/FollowUpSuggestionsPage'
import { NoteSummarizationPage } from '@/features/ai/NoteSummarizationPage'
import { ReportsPage } from '@/features/reports/ReportsPage'
import { SettingsPage } from '@/features/settings/SettingsPage'
import { ProfileSettingsPage } from '@/features/settings/ProfileSettingsPage'
import { SecuritySettingsPage } from '@/features/settings/SecuritySettingsPage'
import { NotificationPage } from '@/features/notifications/NotificationPage'
import { NotFoundPage } from '@/pages/NotFoundPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Navigate to="/dashboard" replace />,
  },
  {
    element: <AuthLayout />,
    children: [
      { path: '/login', element: <LoginPage /> },
      { path: '/register', element: <RegisterPage /> },
      { path: '/forgot-password', element: <ForgotPasswordPage /> },
    ],
  },
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <DashboardLayout />,
        children: [
          { path: '/dashboard', element: <DashboardPage /> },
          { path: '/customers', element: <CustomerListPage /> },
          { path: '/customers/new', element: <CustomerCreatePage /> },
          { path: '/customers/:id', element: <CustomerDetailPage /> },
          { path: '/customers/:id/edit', element: <CustomerEditPage /> },
          { path: '/companies', element: <CompanyListPage /> },
          { path: '/companies/new', element: <CompanyCreatePage /> },
          { path: '/companies/:id', element: <CompanyDetailPage /> },
          { path: '/companies/:id/edit', element: <CompanyEditPage /> },
          { path: '/customers/:customerId/contacts', element: <ContactListPage /> },
          { path: '/customers/:customerId/contacts/new', element: <ContactCreatePage /> },
          { path: '/leads', element: <LeadListPage /> },
          { path: '/leads/new', element: <LeadCreatePage /> },
          { path: '/leads/:id', element: <LeadDetailPage /> },
          { path: '/leads/:id/edit', element: <LeadEditPage /> },
          { path: '/pipeline', element: <PipelinePage /> },
          { path: '/deals/new', element: <DealCreatePage /> },
          { path: '/tasks', element: <TaskListPage /> },
          { path: '/tasks/new', element: <TaskCreatePage /> },
          { path: '/meetings', element: <MeetingListPage /> },
          { path: '/meetings/new', element: <MeetingCreatePage /> },
          { path: '/emails', element: <EmailHistoryPage /> },
          {
            path: '/ai',
            element: <AIIndexPage />,
          },
          { path: '/ai/email-generator', element: <EmailGeneratorPage /> },
          { path: '/ai/lead-scoring', element: <LeadScoringPage /> },
          { path: '/ai/follow-up', element: <FollowUpSuggestionsPage /> },
          { path: '/ai/summarize', element: <NoteSummarizationPage /> },
          { path: '/reports', element: <ReportsPage /> },
          { path: '/settings', element: <SettingsPage /> },
          { path: '/settings/profile', element: <ProfileSettingsPage /> },
          { path: '/settings/security', element: <SecuritySettingsPage /> },
          { path: '/notifications', element: <NotificationPage /> },
        ],
      },
    ],
  },
  { path: '*', element: <NotFoundPage /> },
])
