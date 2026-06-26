import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import toast from 'react-hot-toast'
import { Plus, GitBranch, Trash2, Play } from 'lucide-react'

export default function Workflows() {
  const [showCreate, setShowCreate] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const queryClient = useQueryClient()
  const navigate = useNavigate()

  const { data: workflows, isLoading } = useQuery({
    queryKey: ['workflows'],
    queryFn: () => api.get('/workflows/').then((r) => r.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => api.post('/workflows/', data),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['workflows'] })
      setShowCreate(false)
      setName('')
      setDescription('')
      navigate(`/workflows/${res.data.id}`)
      toast.success('Workflow created!')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/workflows/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflows'] })
      toast.success('Workflow deleted')
    },
  })

  const executeMutation = useMutation({
    mutationFn: (id: string) => api.post(`/workflows/${id}/execute`),
    onSuccess: () => {
      toast.success('Workflow execution started!')
      queryClient.invalidateQueries({ queryKey: ['workflows'] })
    },
    onError: (err: any) => {
      toast.error(err.response?.data?.detail || 'Execution failed')
    },
  })

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Workflows</h1>
          <p className="text-gray-600 mt-1">Create and manage your AI automations</p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-2 px-4 py-2 bg-brand-600 text-white rounded-lg hover:bg-brand-700"
        >
          <Plus className="w-4 h-4" />
          New Workflow
        </button>
      </div>

      {showCreate && (
        <div className="bg-white rounded-xl border p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">Create Workflow</h3>
          <div className="space-y-4">
            <input
              type="text"
              placeholder="Workflow name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-brand-500"
            />
            <input
              type="text"
              placeholder="Description (optional)"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-brand-500"
            />
            <div className="flex gap-2">
              <button
                onClick={() => createMutation.mutate({ name, description })}
                disabled={!name}
                className="px-4 py-2 bg-brand-600 text-white rounded-lg hover:bg-brand-700 disabled:opacity-50"
              >
                Create
              </button>
              <button
                onClick={() => setShowCreate(false)}
                className="px-4 py-2 border rounded-lg hover:bg-gray-50"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {isLoading ? (
        <div className="text-center py-12 text-gray-500">Loading...</div>
      ) : workflows?.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border">
          <GitBranch className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No workflows yet</h3>
          <p className="text-gray-500 mb-4">Create your first AI automation workflow</p>
          <button
            onClick={() => setShowCreate(true)}
            className="px-4 py-2 bg-brand-600 text-white rounded-lg hover:bg-brand-700"
          >
            Create Workflow
          </button>
        </div>
      ) : (
        <div className="grid gap-4">
          {workflows?.map((wf: any) => (
            <div
              key={wf.id}
              className="bg-white rounded-xl border p-6 hover:border-brand-200 transition-colors"
            >
              <div className="flex items-center justify-between">
                <div
                  className="cursor-pointer flex-1"
                  onClick={() => navigate(`/workflows/${wf.id}`)}
                >
                  <div className="flex items-center gap-3">
                    <h3 className="text-lg font-medium text-gray-900">{wf.name}</h3>
                    <span
                      className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                        wf.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
                      }`}
                    >
                      {wf.is_active ? 'Active' : 'Draft'}
                    </span>
                  </div>
                  <p className="text-sm text-gray-500 mt-1">{wf.description || 'No description'}</p>
                  <div className="flex gap-4 mt-2 text-xs text-gray-400">
                    <span>{wf.nodes.length} nodes</span>
                    <span>{wf.run_count} runs</span>
                    <span>Trigger: {wf.trigger_type}</span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => executeMutation.mutate(wf.id)}
                    disabled={wf.nodes.length === 0}
                    className="p-2 text-green-600 hover:bg-green-50 rounded-lg disabled:opacity-30"
                    title="Run workflow"
                  >
                    <Play className="w-5 h-5" />
                  </button>
                  <button
                    onClick={() => deleteMutation.mutate(wf.id)}
                    className="p-2 text-red-500 hover:bg-red-50 rounded-lg"
                    title="Delete workflow"
                  >
                    <Trash2 className="w-5 h-5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
