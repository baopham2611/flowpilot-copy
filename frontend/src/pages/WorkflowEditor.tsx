import { useCallback, useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import ReactFlow, {
  addEdge,
  Background,
  Controls,
  Connection,
  useNodesState,
  useEdgesState,
  Node,
  Edge,
} from 'reactflow'
import 'reactflow/dist/style.css'
import api from '../services/api'
import toast from 'react-hot-toast'
import { Save, Play, ChevronUp, ChevronDown } from 'lucide-react'

const NODE_TYPES = [
  { type: 'input', label: 'Input', color: '#16a34a' },
  { type: 'output', label: 'Output', color: '#dc2626' },
  { type: 'router', label: 'Router', color: '#ea580c' },
  { type: 'ai_prompt', label: 'AI-Agent', color: '#6366f1' },
  { type: 'web_search', label: 'Web-Search', color: '#059669' },
  { type: 'http_request', label: 'HTTP-Request', color: '#0ea5e9' },
  { type: 'transform', label: 'Transform', color: '#10b981' },
  { type: 'condition', label: 'Condition', color: '#f59e0b' },
  { type: 'delay', label: 'Delay', color: '#6b7280' },
]

export default function WorkflowEditor() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const [selectedNode, setSelectedNode] = useState<Node | null>(null)
  const [nodeConfig, setNodeConfig] = useState<Record<string, any>>({})
  const [showResults, setShowResults] = useState(false)
  const [pollingEnabled, setPollingEnabled] = useState(false)
  const [inputQuestion, setInputQuestion] = useState('')

  const { data: workflow } = useQuery({
    queryKey: ['workflow', id],
    queryFn: () => api.get(`/workflows/${id}`).then((r) => r.data),
  })

  const { data: executions } = useQuery({
    queryKey: ['executions', id],
    queryFn: () => api.get(`/workflows/${id}/executions`).then((r) => r.data),
    refetchInterval: pollingEnabled ? 2000 : false,
  })

  useEffect(() => {
    if (pollingEnabled && executions?.[0]?.status !== 'running') {
      setPollingEnabled(false)
    }
  }, [executions, pollingEnabled])

  useEffect(() => {
    if (workflow) {
      const flowNodes: Node[] = workflow.nodes.map((n: any) => ({
        id: n.id,
        position: { x: n.position_x, y: n.position_y },
        data: { label: n.label, nodeType: n.node_type, config: n.config },
        style: {
          background: NODE_TYPES.find((t) => t.type === n.node_type)?.color || '#6b7280',
          color: 'white',
          borderRadius: '8px',
          padding: '10px 16px',
          border: 'none',
          fontSize: '14px',
          fontWeight: 500,
        },
      }))
      const flowEdges: Edge[] = workflow.edges.map((e: any) => ({
        id: e.id,
        source: e.source_node_id,
        target: e.target_node_id,
        animated: true,
      }))
      setNodes(flowNodes)
      setEdges(flowEdges)
    }
  }, [workflow, setNodes, setEdges])

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge({ ...params, animated: true }, eds)),
    [setEdges]
  )

  const addNode = (type: string, label: string, color: string) => {
    const newNode: Node = {
      id: `node_${Date.now()}`,
      position: { x: 250 + Math.random() * 200, y: 100 + nodes.length * 120 },
      data: { label, nodeType: type, config: {} },
      style: {
        background: color,
        color: 'white',
        borderRadius: '8px',
        padding: '10px 16px',
        border: 'none',
        fontSize: '14px',
        fontWeight: 500,
      },
    }
    setNodes((nds) => [...nds, newNode])
  }

  const saveMutation = useMutation({
    mutationFn: () => {
      const payload = {
        nodes: nodes.map((n) => ({
          temp_id: n.id,
          node_type: n.data.nodeType,
          label: n.data.label,
          config: Object.fromEntries(Object.entries({ ...n.data.config, ...nodeConfig[n.id] }).filter(([k]) => !k.startsWith('_'))),
          position_x: Math.round(n.position.x),
          position_y: Math.round(n.position.y),
        })),
        edges: edges.map((e) => ({
          source_node_id: e.source,
          target_node_id: e.target,
        })),
      }
      return api.put(`/workflows/${id}`, payload)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflow', id] })
      toast.success('Workflow saved!')
    },
  })

  const executeMutation = useMutation({
    mutationFn: () => api.post(`/workflows/${id}/execute`, inputQuestion ? { question: inputQuestion } : {}),
    onSuccess: () => {
      toast.success('Execution started!')
      setShowResults(true)
      setPollingEnabled(true)
    },
    onError: (err: any) => toast.error(err.response?.data?.detail || 'Failed'),
  })

  const hasInputNode = nodes.some((n) => n.data.nodeType === 'input' || n.data.nodeType === 'router')

  return (
    <div className="h-full flex flex-col">
      <div className="flex-1 flex min-h-0">
        {/* Left sidebar - nodes & config */}
        <div className="w-64 bg-white border-r p-4 overflow-auto">
          <h3 className="text-sm font-semibold text-gray-900 mb-3">Add Nodes</h3>
          <div className="space-y-2">
            {NODE_TYPES.map((nt) => (
              <button
                key={nt.type}
                onClick={() => addNode(nt.type, nt.label, nt.color)}
                className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm hover:bg-gray-50 border transition-colors"
              >
                <div className="w-3 h-3 rounded-full" style={{ background: nt.color }} />
                {nt.label}
              </button>
            ))}
          </div>

          {selectedNode && (
            <div className="mt-6 pt-6 border-t">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-semibold text-gray-900">Node Config</h3>
                <button
                  onClick={() => {
                    setNodes((nds) => nds.filter((n) => n.id !== selectedNode.id))
                    setEdges((eds) => eds.filter((e) => e.source !== selectedNode.id && e.target !== selectedNode.id))
                    setSelectedNode(null)
                  }}
                  className="p-1 text-red-400 hover:text-red-600 hover:bg-red-50 rounded"
                  title="Delete node"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                </button>
              </div>
              <input
                className="w-full px-2 py-1.5 border rounded text-xs mb-2 font-medium"
                value={nodeConfig[selectedNode.id]?._label ?? selectedNode.data.label}
                onChange={(e) => {
                  const newLabel = e.target.value
                  setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], _label: newLabel } })
                  setNodes((nds) => nds.map((n) => n.id === selectedNode.id ? { ...n, data: { ...n.data, label: newLabel } } : n))
                }}
              />
              {selectedNode.data.nodeType === 'ai_prompt' && (
                <div className="space-y-2">
                  <label className="text-xs text-gray-500">Description (for router visibility)</label>
                  <input
                    placeholder="What this agent does..."
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.description || selectedNode.data.config?.description || ''}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], description: e.target.value } })
                    }
                  />
                  <label className="text-xs text-gray-500">Prompt</label>
                  <textarea
                    placeholder="Enter prompt... Use {{input}} for message"
                    className="w-full px-2 py-1.5 border rounded text-xs h-24 resize-none"
                    value={nodeConfig[selectedNode.id]?.prompt || selectedNode.data.config?.prompt || ''}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], prompt: e.target.value } })
                    }
                  />
                  <select
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.model || selectedNode.data.config?.model || 'claude-sonnet-4-6'}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], model: e.target.value } })
                    }
                  >
                    <option value="claude-sonnet-4-6">Claude Sonnet 4.6</option>
                    <option value="claude-opus-4-8">Claude Opus 4.8</option>
                    <option value="gpt-4o">GPT-4o</option>
                  </select>
                </div>
              )}
              {selectedNode.data.nodeType === 'router' && (
                <div className="space-y-2">
                  <p className="text-xs text-gray-500">Routes to downstream agents based on the message. Connect this node to multiple agents — the router reads their labels and descriptions to decide.</p>
                  <select
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.model || selectedNode.data.config?.model || 'claude-sonnet-4-6'}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], model: e.target.value } })
                    }
                  >
                    <option value="claude-sonnet-4-6">Claude Sonnet 4.6</option>
                    <option value="claude-opus-4-8">Claude Opus 4.8</option>
                  </select>
                </div>
              )}
              {selectedNode.data.nodeType === 'input' && (
                <p className="text-xs text-gray-500">Entry point for the workflow. Receives the user message or API request body.</p>
              )}
              {selectedNode.data.nodeType === 'output' && (
                <p className="text-xs text-gray-500">Returns the final response. Passes through the last step's output.</p>
              )}
              {selectedNode.data.nodeType === 'http_request' && (
                <div className="space-y-2">
                  <input
                    placeholder="URL"
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.url || selectedNode.data.config?.url || ''}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], url: e.target.value } })
                    }
                  />
                  <select
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.method || selectedNode.data.config?.method || 'GET'}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], method: e.target.value } })
                    }
                  >
                    <option value="GET">GET</option>
                    <option value="POST">POST</option>
                    <option value="PUT">PUT</option>
                    <option value="DELETE">DELETE</option>
                  </select>
                </div>
              )}
              {selectedNode.data.nodeType === 'web_search' && (
                <div className="space-y-2">
                  <label className="text-xs text-gray-500">Description (for router visibility)</label>
                  <input
                    placeholder="What this search does..."
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.description || selectedNode.data.config?.description || ''}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], description: e.target.value } })
                    }
                  />
                  <label className="text-xs text-gray-500">Search query</label>
                  <input
                    placeholder="Use {{input}} for dynamic query"
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.query || selectedNode.data.config?.query || ''}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], query: e.target.value } })
                    }
                  />
                  <label className="text-xs text-gray-500">Max results</label>
                  <input
                    type="number"
                    min={1}
                    max={10}
                    className="w-full px-2 py-1.5 border rounded text-xs"
                    value={nodeConfig[selectedNode.id]?.max_results || selectedNode.data.config?.max_results || 5}
                    onChange={(e) =>
                      setNodeConfig({ ...nodeConfig, [selectedNode.id]: { ...nodeConfig[selectedNode.id], max_results: parseInt(e.target.value) } })
                    }
                  />
                </div>
              )}
            </div>
          )}
        </div>

        {/* Main canvas area */}
        <div className="flex-1 relative">
          <div className="absolute top-4 right-4 z-10 flex items-center gap-2">
            {hasInputNode && (
              <input
                type="text"
                placeholder="Ask a question..."
                className="px-3 py-1.5 border rounded-lg shadow-sm text-sm w-64"
                value={inputQuestion}
                onChange={(e) => setInputQuestion(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter' && inputQuestion) executeMutation.mutate() }}
              />
            )}
            <button
              onClick={() => saveMutation.mutate()}
              className="flex items-center gap-2 px-3 py-1.5 bg-white border rounded-lg shadow-sm hover:bg-gray-50 text-sm"
            >
              <Save className="w-4 h-4" />
              Save
            </button>
            <button
              onClick={() => executeMutation.mutate()}
              disabled={nodes.length === 0 || pollingEnabled}
              className="flex items-center gap-2 px-3 py-1.5 bg-brand-600 text-white rounded-lg shadow-sm hover:bg-brand-700 text-sm disabled:opacity-50"
            >
              {pollingEnabled ? (
                <>
                  <svg className="w-4 h-4 animate-spin" viewBox="0 0 24 24" fill="none"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
                  Running...
                </>
              ) : (
                <>
                  <Play className="w-4 h-4" />
                  Run
                </>
              )}
            </button>
          </div>

          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={(_, node) => setSelectedNode(node)}
            onPaneClick={() => setSelectedNode(null)}
            fitView
          >
            <Background />
            <Controls />
          </ReactFlow>
        </div>
      </div>

      {/* Bottom results panel */}
      <div className={`border-t bg-white transition-all ${showResults ? 'h-72' : 'h-9'}`}>
        <button
          onClick={() => {
            setShowResults(!showResults)
            if (!showResults) queryClient.invalidateQueries({ queryKey: ['executions', id] })
          }}
          className="w-full h-9 flex items-center justify-between px-4 hover:bg-gray-50 border-b"
        >
          <span className="text-xs font-semibold text-gray-700 flex items-center gap-2">
            Execution Results
            {executions?.length > 0 && (
              <span className="text-gray-400 font-normal">({executions.length})</span>
            )}
            {pollingEnabled && (
              <span className="flex items-center gap-1 text-brand-600 font-normal">
                <svg className="w-3 h-3 animate-spin" viewBox="0 0 24 24" fill="none"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
                Processing...
              </span>
            )}
          </span>
          {showResults ? <ChevronDown className="w-3.5 h-3.5 text-gray-400" /> : <ChevronUp className="w-3.5 h-3.5 text-gray-400" />}
        </button>

        {showResults && (
          <div className="h-[calc(100%-2.25rem)] overflow-auto p-4 flex gap-4">
            {executions?.slice(0, 5).map((exec: any) => (
              <div key={exec.id} className="min-w-[320px] max-w-[400px] flex-shrink-0 border rounded-lg p-3 overflow-auto">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`inline-block w-2 h-2 rounded-full ${
                    exec.status === 'completed' ? 'bg-green-500' :
                    exec.status === 'failed' ? 'bg-red-500' :
                    'bg-yellow-500 animate-pulse'
                  }`} />
                  <span className="text-xs font-medium text-gray-700 capitalize">{exec.status}</span>
                  {exec.tokens_used > 0 && (
                    <span className="text-xs text-gray-400">{exec.tokens_used} tokens</span>
                  )}
                  {exec.duration_ms && (
                    <span className="text-xs text-gray-400">{(exec.duration_ms / 1000).toFixed(1)}s</span>
                  )}
                  <span className="text-xs text-gray-400 ml-auto">{new Date(exec.created_at).toLocaleTimeString()}</span>
                </div>
                {exec.error && (
                  <p className="text-xs text-red-600 bg-red-50 p-2 rounded mb-2">{exec.error}</p>
                )}
                {exec.output_data && (
                  <div className="space-y-2">
                    {Object.entries(exec.output_data).map(([nodeId, output]: [string, any]) => (
                      output && (
                        <div key={nodeId} className="bg-gray-50 p-2 rounded">
                          <p className="text-xs text-gray-800 whitespace-pre-wrap max-h-40 overflow-auto">
                            {typeof output === 'string' ? output : JSON.stringify(output, null, 2)}
                          </p>
                        </div>
                      )
                    ))}
                  </div>
                )}
              </div>
            ))}
            {!executions?.length && (
              <p className="text-xs text-gray-500">No executions yet. Click Run to execute the workflow.</p>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
