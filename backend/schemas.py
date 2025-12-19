"""
TensionField Pydantic Schemas

Comprehensive data validation and serialization schemas for the Role, Obligation & Expectation Conflict Engine.
All API endpoints use these schemas for request/response handling.
"""

from typing import List, Optional, Dict, Any, Union, TypeVar, Generic
from datetime import datetime
from pydantic import BaseModel, Field, validator, root_validator
from enum import Enum

T = TypeVar('T')


class SimulationStatus(str, Enum):
    """Enumeration of simulation statuses."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class ActorBase(BaseModel):
    """Base schema for Actor entities."""
    name: str = Field(..., min_length=1, max_length=100)
    base_capacity: float = Field(1.0, ge=0.0, le=10.0)
    resilience: float = Field(0.5, ge=0.0, le=1.0)

    @validator('name')
    def name_must_be_unique(cls, v):
        # In a real implementation, this would check database uniqueness
        return v


class ActorCreate(ActorBase):
    """Schema for creating new actors."""
    pass


class ActorUpdate(BaseModel):
    """Schema for updating existing actors."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    base_capacity: Optional[float] = Field(None, ge=0.0, le=10.0)
    resilience: Optional[float] = Field(None, ge=0.0, le=1.0)


class Actor(ActorBase):
    """Complete Actor schema with all fields."""
    id: int
    current_tension: float = Field(0.0, ge=0.0)
    identity_coherence: float = Field(1.0, ge=0.0, le=1.0)
    created_at: datetime
    updated_at: datetime
    role_count: int = Field(0, ge=0)

    class Config:
        from_attributes = True


class RoleBase(BaseModel):
    """Base schema for Role entities."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    base_priority: float = Field(0.5, ge=0.0, le=1.0)
    cost_factor: float = Field(0.3, ge=0.0, le=1.0)
    risk_level: float = Field(0.2, ge=0.0, le=1.0)


class RoleCreate(RoleBase):
    """Schema for creating new roles."""
    pass


class RoleUpdate(BaseModel):
    """Schema for updating existing roles."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    base_priority: Optional[float] = Field(None, ge=0.0, le=1.0)
    cost_factor: Optional[float] = Field(None, ge=0.0, le=1.0)
    risk_level: Optional[float] = Field(None, ge=0.0, le=1.0)


class Role(RoleBase):
    """Complete Role schema with all fields."""
    id: int
    activation_level: float = Field(0.0, ge=0.0, le=1.0)
    current_load: float = Field(0.0, ge=0.0)
    tension_contribution: float = Field(0.0, ge=0.0)
    stability_index: float = Field(1.0, ge=0.0, le=1.0)
    created_at: datetime
    updated_at: datetime
    actor_count: int = Field(0, ge=0)
    obligation_count: int = Field(0, ge=0)

    class Config:
        from_attributes = True


class ObligationBase(BaseModel):
    """Base schema for Obligation entities."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    base_load: float = Field(0.5, ge=0.0, le=5.0)
    deadline_steps: Optional[int] = Field(None, ge=1, le=10000)
    fulfillment_cost: float = Field(0.1, ge=0.0, le=1.0)
    priority_boost: float = Field(0.0, ge=0.0, le=1.0)


class ObligationCreate(ObligationBase):
    """Schema for creating new obligations."""
    pass


class ObligationUpdate(BaseModel):
    """Schema for updating existing obligations."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    base_load: Optional[float] = Field(None, ge=0.0, le=5.0)
    deadline_steps: Optional[int] = Field(None, ge=1, le=10000)
    fulfillment_cost: Optional[float] = Field(None, ge=0.0, le=1.0)
    priority_boost: Optional[float] = Field(None, ge=0.0, le=1.0)


class Obligation(ObligationBase):
    """Complete Obligation schema with all fields."""
    id: int
    completion_status: float = Field(0.0, ge=0.0, le=1.0)
    tension_generated: float = Field(0.0, ge=0.0)
    spillover_risk: float = Field(0.1, ge=0.0, le=1.0)
    created_at: datetime
    updated_at: datetime
    role_count: int = Field(0, ge=0)

    class Config:
        from_attributes = True


class ContextBase(BaseModel):
    """Base schema for Context entities."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    pressure_level: float = Field(0.5, ge=0.0, le=3.0)
    duration_steps: Optional[int] = Field(None, ge=1, le=1000)
    activation_probability: float = Field(1.0, ge=0.0, le=1.0)
    decay_rate: float = Field(0.1, ge=0.0, le=1.0)


class ContextCreate(ContextBase):
    """Schema for creating new contexts."""
    pass


class ContextUpdate(BaseModel):
    """Schema for updating existing contexts."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    pressure_level: Optional[float] = Field(None, ge=0.0, le=3.0)
    duration_steps: Optional[int] = Field(None, ge=1, le=1000)
    activation_probability: Optional[float] = Field(None, ge=0.0, le=1.0)
    decay_rate: Optional[float] = Field(None, ge=0.0, le=1.0)


class Context(ContextBase):
    """Complete Context schema with all fields."""
    id: int
    current_intensity: float = Field(0.0, ge=0.0, le=3.0)
    created_at: datetime
    updated_at: datetime
    role_count: int = Field(0, ge=0)
    simulation_count: int = Field(0, ge=0)

    class Config:
        from_attributes = True


class ActorRoleAssignment(BaseModel):
    """Schema for assigning roles to actors."""
    actor_id: int
    role_id: int
    priority_weight: float = Field(1.0, ge=0.0, le=5.0)


class RoleObligationAssignment(BaseModel):
    """Schema for assigning obligations to roles."""
    role_id: int
    obligation_id: int
    load_factor: float = Field(1.0, ge=0.1, le=3.0)


class ContextRoleInfluence(BaseModel):
    """Schema for defining context influence on roles."""
    context_id: int
    role_id: int
    pressure_modifier: float = Field(0.0, ge=-2.0, le=2.0)
    activation_boost: float = Field(0.0, ge=-1.0, le=1.0)


class SimulationCreate(BaseModel):
    """Schema for creating new simulations."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    actor_id: int
    max_steps: int = Field(1000, ge=1, le=10000)
    dt: float = Field(1.0, ge=0.01, le=10.0)
    context_ids: List[int] = Field(default_factory=list)


class SimulationUpdate(BaseModel):
    """Schema for updating simulations."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    max_steps: Optional[int] = Field(None, ge=1, le=10000)
    dt: Optional[float] = Field(None, ge=0.01, le=10.0)
    status: Optional[SimulationStatus]


class Simulation(SimulationCreate):
    """Complete Simulation schema."""
    id: str
    status: SimulationStatus = SimulationStatus.PENDING
    current_step: int = 0
    total_tension: float = 0.0
    conflict_count: int = 0
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    updated_at: datetime

    class Config:
        from_attributes = True


class SimulationStep(BaseModel):
    """Schema for simulation step data."""
    step: int
    dt: float
    timestamp: datetime

    # Actor state
    actor_tension: float
    actor_coherence: float
    actor_capacity: float

    # Role states
    role_states: Dict[str, Dict[str, Any]] = Field(default_factory=dict)

    # Obligation states
    obligation_states: Dict[str, Dict[str, Any]] = Field(default_factory=dict)

    # Context states
    context_states: Dict[str, Dict[str, Any]] = Field(default_factory=dict)

    # Tension metrics
    tension_distribution: Dict[str, float] = Field(default_factory=dict)
    conflict_indicators: Dict[str, float] = Field(default_factory=dict)
    identity_strain: float = 0.0

    # Performance metrics
    computation_time_ms: float = 0.0
    memory_usage_mb: float = 0.0


class SimulationSnapshot(BaseModel):
    """Schema for complete simulation snapshots."""
    simulation_id: str
    step: int
    data: Dict[str, Any]
    compressed: bool = False
    created_at: datetime


class MetricData(BaseModel):
    """Schema for metric data points."""
    step: int
    name: str
    value: float
    timestamp: datetime


class TensionAnalytics(BaseModel):
    """Schema for tension analysis results."""
    simulation_id: str
    total_steps: int
    average_tension: float
    peak_tension: float
    tension_volatility: float
    role_stability_score: float
    obligation_fulfillment_rate: float
    identity_strain_score: float
    conflict_frequency: float
    spillover_events: int
    role_collapse_events: int

    # Time series data
    tension_timeline: List[Dict[str, Union[int, float]]] = Field(default_factory=list)
    role_activation_timeline: List[Dict[str, Any]] = Field(default_factory=list)
    conflict_timeline: List[Dict[str, Any]] = Field(default_factory=list)


class SimulationRunRequest(BaseModel):
    """Schema for simulation run requests."""
    simulation_id: str
    steps: Optional[int] = Field(None, ge=1, le=10000)
    dt: Optional[float] = Field(None, ge=0.01, le=10.0)
    real_time: bool = False
    snapshot_frequency: int = Field(50, ge=1, le=1000)


class SimulationRunResponse(BaseModel):
    """Schema for simulation run responses."""
    simulation_id: str
    status: SimulationStatus
    current_step: int
    total_steps: int
    execution_time_ms: float
    errors: List[str] = Field(default_factory=list)


class DSLCompileRequest(BaseModel):
    """Schema for DSL compilation requests."""
    code: str = Field(..., min_length=1, max_length=1000000)
    optimize: bool = True
    validate_semantics: bool = True


class DSLCompileResponse(BaseModel):
    """Schema for DSL compilation responses."""
    success: bool
    compiled_program: Optional[Dict[str, Any]]
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    compilation_time_ms: float


class DSLValidationError(BaseModel):
    """Schema for DSL validation errors."""
    line: int
    column: int
    message: str
    error_code: str
    severity: str = "error"  # error, warning, info


class SystemHealth(BaseModel):
    """Schema for system health status."""
    database_connected: bool
    redis_connected: bool
    engine_status: str
    active_simulations: int
    total_simulations: int
    memory_usage_mb: float
    cpu_usage_percent: float
    uptime_seconds: float


class PaginationParams(BaseModel):
    """Schema for pagination parameters."""
    page: int = Field(1, ge=1)
    per_page: int = Field(50, ge=1, le=1000)
    sort_by: Optional[str] = None
    sort_order: str = Field("asc", pattern="^(asc|desc)$")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic schema for paginated responses."""
    items: List[T]
    total: int
    page: int
    per_page: int
    pages: int
    has_next: bool
    has_prev: bool


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class SuccessResponse(BaseModel):
    """Schema for success responses."""
    success: bool = True
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Type aliases for common response types
ActorsResponse = PaginatedResponse[Actor]
RolesResponse = PaginatedResponse[Role]
ContextsResponse = PaginatedResponse[Context]
SimulationsResponse = PaginatedResponse[Simulation]
ObligationsResponse = PaginatedResponse[Obligation]


class BatchOperationRequest(BaseModel):
    """Schema for batch operations."""
    operations: List[Dict[str, Any]]
    continue_on_error: bool = False
    transaction_mode: bool = True


class BatchOperationResponse(BaseModel):
    """Schema for batch operation responses."""
    success_count: int
    error_count: int
    total_operations: int
    results: List[Dict[str, Any]]
    errors: List[Dict[str, Any]]


class ExportRequest(BaseModel):
    """Schema for data export requests."""
    entity_type: str  # actors, roles, simulations, etc.
    format: str = Field("json", pattern="^(json|csv|xml)$")
    filters: Dict[str, Any] = Field(default_factory=dict)
    include_related: bool = True
    compression: bool = False


class ImportRequest(BaseModel):
    """Schema for data import requests."""
    entity_type: str
    data: Union[str, Dict[str, Any], List[Dict[str, Any]]]
    format: str = Field("json", pattern="^(json|csv|xml)$")
    update_existing: bool = False
    validate_only: bool = False


class ConfigurationUpdate(BaseModel):
    """Schema for configuration updates."""
    section: str
    key: str
    value: Any

    @validator('value')
    def validate_value_type(cls, v):
        # Allow basic types for configuration
        allowed_types = (str, int, float, bool, list, dict)
        if not isinstance(v, allowed_types):
            raise ValueError(f"Configuration value must be one of: {allowed_types}")
        return v


class PerformanceMetrics(BaseModel):
    """Schema for performance monitoring metrics."""
    timestamp: datetime
    request_count: int
    error_count: int
    average_response_time_ms: float
    p95_response_time_ms: float
    p99_response_time_ms: float
    memory_usage_mb: float
    cpu_usage_percent: float
    active_connections: int
    queue_depth: int


class TFLCompileRequest(BaseModel):
    """Schema for TFL compilation requests."""
    source_code: str
    optimization_level: Optional[str] = "standard"
    validate_syntax: bool = True
    include_metadata: bool = False


class TFLCompileResponse(BaseModel):
    """Schema for TFL compilation responses."""
    success: bool
    compiled_code: Optional[str] = None
    ast: Optional[Dict[str, Any]] = None
    errors: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class ScenarioCreate(BaseModel):
    """Schema for scenario creation requests."""
    name: str
    description: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class ScenarioRunRequest(BaseModel):
    """Schema for scenario execution requests."""
    max_steps: Optional[int] = 1000
    real_time: bool = False
    collect_metrics: bool = True
    snapshot_frequency: Optional[int] = 10
