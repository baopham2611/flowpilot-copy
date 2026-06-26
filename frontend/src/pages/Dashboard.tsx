import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { useAuthStore } from '../store/auth'
import { GitBranch, Play, Zap, TrendingUp, Plus } from 'lucide-react'

export default function Dashboard() {
  const user = useAuthStore((s) => s.user)

  const { data: workflows } = useQuery({
    queryKey: ['workflows'],
    queryFn: () => api.get('/workflows/').then((r) => r.data),
  })

  const { data: subscription } = useQuery({
    queryKey: ['subscription'],
    queryFn: () => api.get('/billing/subscription').then((r) => r.data),
  })

  const totalRuns = workflows?.reduce((acc: number, wf: any) => acc + wf.run_count, 0) || 0
  const activeWorkflows = workflows?.filter((wf: any) => wf.is_active).length || 0

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.full_name?.split(' ')[0]}
        </h1>
        <p className="text-gray-600 mt-1">Here's what's happening with your automations</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <StatCard icon={GitBranch} label="Workflows" value={workflows?.length || 0} color="brand" />
        <StatCard icon={Zap} label="Active" value={activeWorkflows} color="green" />
        <StatCard icon={Play} label="Total Runs" value={totalRuns} color="blue" />
        <StatCard
          icon={TrendingUp}
          label="Usage"
          value={`${subscription?.executions_used || 0}/${subscription?.executions_limit || 100}`}
          color="purple"
        />
      </div>

      <div className="bg-white rounded-xl border p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Recent Workflows</h2>
          <Link
            to="/workflows"
            className="flex items-center gap-1 px-3 py-1.5 bg-brand-600 text-white text-sm rounded-lg hover:bg-brand-700"
          >
            <Plus className="w-4 h-4" />
            New Workflow
          </Link>
        </div>

        {workflows?.length === 0 ? (
          <div className="text-center py-12">
            <GitBranch className="w-12 h-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">No workflows yet. Create your first automation!</p>
          </div>
        ) : (
          <div className="space-y-3">
            {workflows?.slice(0, 5).map((wf: any) => (
              <Link
                key={wf.id}
                to={`/workflows/${wf.id}`}
                className="flex items-center justify-between p-4 rounded-lg border hover:border-brand-200 hover:bg-brand-50/50 transition-colors"
              >
                <div>
                  <p className="font-medium text-gray-900">{wf.name}</p>
                  <p className="text-sm text-gray-500">{wf.description || 'No description'}</p>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm text-gray-500">{wf.run_count} runs</span>
                  <span
                    className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                      wf.is_active
                        ? 'bg-green-100 text-green-700'
                        : 'bg-gray-100 text-gray-600'
                    }`}
                  >
                    {wf.is_active ? 'Active' : 'Draft'}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function StatCard({ icon: Icon, label, value, color }: any) {
  const colors: Record<string, string> = {
    brand: 'bg-brand-50 text-brand-600',
    green: 'bg-green-50 text-green-600',
    blue: 'bg-blue-50 text-blue-600',
    purple: 'bg-purple-50 text-purple-600',
  }

  return (
    <div className="bg-white rounded-xl border p-6">
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center mb-3 ${colors[color]}`}>
        <Icon className="w-5 h-5" />
      </div>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
      <p className="text-sm text-gray-500">{label}</p>
    </div>
  )
}
