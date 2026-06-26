from pydantic import BaseModel


class NodeConfig(BaseModel):
    temp_id: str | None = None
    node_type: str
    label: str
    config: dict = {}
    position_x: int = 0
    position_y: int = 0


class EdgeConfig(BaseModel):
    source_node_id: str
    target_node_id: str
    condition: dict | None = None


class WorkflowCreate(BaseModel):
    name: str
    description: str | None = None
    trigger_type: str = "manual"
    trigger_config: dict | None = None
    nodes: list[NodeConfig] = []
    edges: list[EdgeConfig] = []


class WorkflowUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None
    trigger_type: str | None = None
    trigger_config: dict | None = None
    nodes: list[NodeConfig] | None = None
    edges: list[EdgeConfig] | None = None


class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: str | None
    is_active: bool
    trigger_type: str
    trigger_config: dict | None
    run_count: int
    last_run_at: str | None
    created_at: str
    nodes: list[dict] = []
    edges: list[dict] = []

    class Config:
        from_attributes = True


class ExecutionResponse(BaseModel):
    id: str
    workflow_id: str
    status: str
    trigger_type: str
    input_data: dict | None
    output_data: dict | None
    error: str | None
    tokens_used: int
    cost_usd: float
    duration_ms: int | None
    created_at: str

    class Config:
        from_attributes = True
