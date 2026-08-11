import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { useQuery } from '@tanstack/react-query'
import { dealsApi } from '@/api/deals'
import { Button, Card, CardContent, Input, Select, Spinner } from '@/components/ui'
import { useAuth } from '@/hooks/useAuth'
import { CURRENCIES } from '@/lib/constants'
import { getErrorMessage } from '@/lib/utils'

interface DealFormValues {
  title: string
  value: number
  currency: string
  pipelineId: string
  stageId: string
  probability: number
  expectedCloseDate: string
  source: string
  notes: string
}

const currencyOptions = CURRENCIES.map((currency) => ({ label: currency.label, value: currency.value }))

export function DealCreatePage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { data: pipelines, isLoading: pipelinesLoading } = useQuery({
    queryKey: ['pipelines'],
    queryFn: () => dealsApi.pipelines.list().then((r) => r.data.data),
  })

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    getValues,
    formState: { errors },
  } = useForm<DealFormValues>({
    defaultValues: {
      title: '',
      value: 0,
      currency: 'USD',
      pipelineId: '',
      stageId: '',
      probability: 0,
      expectedCloseDate: '',
      source: '',
      notes: '',
    },
  })

  const pipelineId = watch('pipelineId')

  const selectedPipeline = (pipelines || []).find((p) => p.id === pipelineId) || null
  const stageOptions = (selectedPipeline?.stages || [])
    .slice()
    .sort((a, b) => a.order - b.order)
    .map((stage) => ({ label: stage.name, value: stage.id }))

  useEffect(() => {
    if (!pipelineId && pipelines && pipelines.length > 0) {
      setValue('pipelineId', pipelines[0].id)
    }
  }, [pipelines, pipelineId, setValue])

  useEffect(() => {
    if (pipelineId && selectedPipeline && !selectedPipeline.stages.some((s) => s.id === getValues('stageId'))) {
      const firstStage = selectedPipeline.stages.slice().sort((a, b) => a.order - b.order)[0]
      if (firstStage) {
        setValue('stageId', firstStage.id)
      }
    }
  }, [pipelineId, selectedPipeline, setValue, getValues])

  if (pipelinesLoading) {
    return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  }
  if (!pipelines || pipelines.length === 0) {
    return <div className="py-12 text-center text-gray-500">No pipeline configured. Create a pipeline to add deals.</div>
  }

  const onSubmit = async (values: DealFormValues) => {
    setSubmitting(true)
    setError('')
    try {
      await dealsApi.create({
        title: values.title,
        value: values.value,
        currency: values.currency,
        pipelineId: values.pipelineId,
        stageId: values.stageId,
        assignedToId: user?.id || undefined,
        probability: values.probability,
        expectedCloseDate: values.expectedCloseDate || undefined,
        source: values.source || undefined,
        notes: values.notes || undefined,
      })
      navigate('/pipeline')
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to create deal'))
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <Link to="/pipeline" className="text-sm text-brand-600">&larr; Back to Pipeline</Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">Add Deal</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Create a new deal in the pipeline</p>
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
                label="Deal Title"
                placeholder="Enterprise renewal"
                error={errors.title?.message}
                {...register('title', { required: 'Title is required' })}
              />
              <Input
                label="Value"
                type="number"
                step="0.01"
                min="0"
                placeholder="25000"
                error={errors.value?.message}
                {...register('value', {
                  required: 'Value is required',
                  valueAsNumber: true,
                  min: { value: 0.01, message: 'Value must be greater than zero' },
                })}
              />
              <Select
                label="Currency"
                options={currencyOptions}
                error={errors.currency?.message}
                {...register('currency')}
              />
              <Select
                label="Pipeline"
                options={(pipelines || []).map((p) => ({ label: p.name, value: p.id }))}
                error={errors.pipelineId?.message}
                {...register('pipelineId', { required: 'Pipeline is required' })}
              />
              <Select
                label="Stage"
                options={stageOptions}
                error={errors.stageId?.message}
                {...register('stageId', { required: 'Stage is required' })}
              />
              <Input
                label="Probability (%)"
                type="number"
                min="0"
                max="100"
                placeholder="25"
                error={errors.probability?.message}
                {...register('probability', {
                  valueAsNumber: true,
                  min: { value: 0, message: 'Minimum 0' },
                  max: { value: 100, message: 'Maximum 100' },
                })}
              />
              <Input
                label="Expected Close Date"
                type="date"
                error={errors.expectedCloseDate?.message}
                {...register('expectedCloseDate')}
              />
              <Input
                label="Source"
                placeholder="Referral"
                error={errors.source?.message}
                {...register('source')}
              />
            </div>

            <Input
              label="Notes"
              placeholder="Additional notes about this deal"
              error={errors.notes?.message}
              {...register('notes')}
            />

            <div className="flex items-center gap-3 pt-2">
              <Button type="submit" loading={submitting}>
                Create Deal
              </Button>
              <Link to="/pipeline">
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
