import { type ReactNode } from 'react'
import { cn } from '@/lib/utils'
import { Skeleton } from './Skeleton'
import type { TableColumn, SortDirection } from '@/types'

interface TableProps<T> {
  columns: TableColumn<T>[]
  data: T[]
  keyExtractor: (item: T) => string
  loading?: boolean
  sortBy?: string
  sortDirection?: SortDirection
  onSort?: (key: string) => void
  emptyMessage?: string
  onRowClick?: (item: T) => void
}

export function Table<T extends object>({
  columns,
  data,
  keyExtractor,
  loading,
  sortBy,
  sortDirection,
  onSort,
  emptyMessage = 'No data found',
  onRowClick,
}: TableProps<T>) {
  if (loading) {
    return <TableSkeleton columns={columns.length} />
  }

  const rows = Array.isArray(data) ? data : []

  if (rows.length === 0) {
    return (
      <div className="flex items-center justify-center py-12">
        <p className="text-gray-500 dark:text-gray-400">{emptyMessage}</p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-gray-200 dark:border-gray-700">
            {columns.map((col) => (
              <th
                key={String(col.key)}
                className={cn(
                  'px-4 py-3 font-medium text-gray-500 dark:text-gray-400',
                  col.sortable && 'cursor-pointer select-none hover:text-gray-700 dark:hover:text-gray-200',
                )}
                onClick={() => col.sortable && onSort?.(String(col.key))}
              >
                <div className="flex items-center gap-1">
                  {col.label}
                  {col.sortable && sortBy === col.key && (
                    <span>{sortDirection === 'asc' ? '↑' : '↓'}</span>
                  )}
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
          {rows.map((item) => (
            <tr
              key={keyExtractor(item)}
              className={cn(
                'transition-colors hover:bg-gray-50 dark:hover:bg-gray-800/50',
                onRowClick && 'cursor-pointer',
              )}
              onClick={() => onRowClick?.(item)}
            >
              {columns.map((col) => (
                <td key={String(col.key)} className="px-4 py-3 text-gray-900 dark:text-gray-200">
                  {col.render ? col.render(item) : ((item as Record<string, unknown>)[String(col.key)] as ReactNode) || '-'}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function TableSkeleton({ columns }: { columns: number }) {
  return (
    <div className="space-y-2">
      <div className="flex gap-4 border-b border-gray-200 px-4 py-3 dark:border-gray-700">
        {Array.from({ length: columns }).map((_, i) => (
          <Skeleton key={i} className="h-4 flex-1" />
        ))}
      </div>
      {Array.from({ length: 5 }).map((_, row) => (
        <div key={row} className="flex gap-4 px-4 py-3">
          {Array.from({ length: columns }).map((_, col) => (
            <Skeleton key={col} className="h-4 flex-1" />
          ))}
        </div>
      ))}
    </div>
  )
}
