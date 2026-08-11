import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { DndContext, DragOverlay, closestCorners, type DragStartEvent, type DragEndEvent } from '@dnd-kit/core'
import { SortableContext, useSortable, verticalListSortingStrategy } from '@dnd-kit/sortable'
import { CSS } from '@dnd-kit/utilities'
import { dealsApi } from '@/api/deals'
import { Card, CardContent, Spinner } from '@/components/ui'
import { formatCurrency } from '@/lib/utils'
import type { Deal, Pipeline } from '@/types'

function DealCard({ deal }: { deal: Deal }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: deal.id })

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  }

  return (
    <div ref={setNodeRef} style={style} {...attributes} {...listeners} className="cursor-grab rounded-lg border border-gray-200 bg-white p-3 shadow-sm hover:shadow-md dark:border-gray-600 dark:bg-gray-700">
      <p className="font-medium text-gray-900 dark:text-white text-sm">{deal.title}</p>
      <p className="mt-1 text-sm font-semibold text-brand-600 dark:text-brand-400">{formatCurrency(deal.value, deal.currency)}</p>
      {deal.customerName && <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">{deal.customerName}</p>}
      <div className="mt-2 flex items-center justify-between">
        <span className="text-xs text-gray-400 dark:text-gray-500">{deal.probability}%</span>
        {deal.expectedCloseDate && <span className="text-xs text-gray-400 dark:text-gray-500">{new Date(deal.expectedCloseDate).toLocaleDateString()}</span>}
      </div>
    </div>
  )
}

export function PipelinePage() {
  const [activeId, setActiveId] = useState<string | null>(null)

  const { data: pipelines } = useQuery({
    queryKey: ['pipelines'],
    queryFn: () => dealsApi.pipelines.list().then((r) => r.data.data),
  })

  const { data: dealsData } = useQuery({
    queryKey: ['deals'],
    queryFn: () => dealsApi.list({ perPage: 100 }).then((r) => r.data.data.data),
  })

  const pipeline: Pipeline | null = pipelines?.[0] || null
  const deals = dealsData || []

  const handleDragStart = (event: DragStartEvent) => {
    setActiveId(event.active.id as string)
  }

  const handleDragEnd = (event: DragEndEvent) => {
    setActiveId(null)
    const { active, over } = event
    if (!over || active.id === over.id) return
  }

  if (!pipeline) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Sales Pipeline</h1>
        <Card><CardContent><p className="text-center py-12 text-gray-500">No pipeline configured. Create a pipeline to get started.</p></CardContent></Card>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">{pipeline.name}</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Drag deals between stages to update progress</p>
      </div>

      <DndContext onDragStart={handleDragStart} onDragEnd={handleDragEnd} collisionDetection={closestCorners}>
        <div className="flex gap-4 overflow-x-auto pb-4">
          {pipeline.stages.sort((a, b) => a.order - b.order).map((stage) => {
            const stageDeals = deals.filter((d) => d.stageId === stage.id)
            const stageValue = stageDeals.reduce((sum, d) => sum + d.value, 0)

            return (
              <div key={stage.id} className="min-w-[280px] flex-shrink-0">
                <div className="mb-3 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="h-3 w-3 rounded-full" style={{ backgroundColor: stage.color }} />
                    <h3 className="font-semibold text-gray-900 dark:text-white">{stage.name}</h3>
                  </div>
                  <span className="text-sm text-gray-500 dark:text-gray-400">{stageDeals.length}</span>
                </div>
                <div className="min-h-[200px] rounded-lg bg-gray-100 p-3 dark:bg-gray-800">
                  <SortableContext items={stageDeals.map((d) => d.id)} strategy={verticalListSortingStrategy}>
                    <div className="space-y-2">
                      {stageDeals.map((deal) => (
                        <DealCard key={deal.id} deal={deal} />
                      ))}
                    </div>
                  </SortableContext>
                  {stageDeals.length > 0 && (
                    <p className="mt-2 text-xs text-gray-400 dark:text-gray-500 text-center">
                      Value: {formatCurrency(stageValue)}
                    </p>
                  )}
                </div>
              </div>
            )
          })}
        </div>
        <DragOverlay>
          {activeId ? <div className="rounded-lg border border-brand-500 bg-white p-3 shadow-lg dark:bg-gray-700"><p className="text-sm">Moving deal...</p></div> : null}
        </DragOverlay>
      </DndContext>
    </div>
  )
}
