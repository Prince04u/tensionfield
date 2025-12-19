"""
TensionField Core Data Models

Comprehensive in-memory data models and state representations for the Role, Obligation & Expectation Conflict Engine.
These models handle the complex state management and computations during simulation execution.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np
from enum import Enum


class EntityStatus(Enum):
    """Status enumeration for entities."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEGRADED = "degraded"
    COLLAPSED = "collapsed"


class ConflictType(Enum):
    """Types of conflicts that can occur."""
    RESOURCE_CONTENTION = "resource_contention"
    PRIORITY_CLASH = "priority_clash"
    DEADLINE_PRESSURE = "deadline_pressure"
    IDENTITY_STRAIN = "identity_strain"
    CAPACITY_OVERLOAD = "capacity_overload"


class TensionSource(Enum):
    """Sources of tension in the system."""
    OBLIGATION_LOAD = "obligation_load"
    ROLE_CONFLICT = "role_conflict"
    CONTEXT_PRESSURE = "context_pressure"
    IDENTITY_STRAIN = "identity_strain"
    RESOURCE_SCARCITY = "resource_scarcity"


@dataclass
class Vector3D:
    """Three-dimensional vector for spatial computations."""
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def magnitude(self) -> float:
        """Calculate vector magnitude."""
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)

    def normalize(self) -> 'Vector3D':
        """Return normalized vector."""
        mag = self.magnitude()
        if mag == 0:
            return Vector3D(0, 0, 0)
        return Vector3D(self.x/mag, self.y/mag, self.z/mag)

    def dot(self, other: 'Vector3D') -> float:
        """Calculate dot product with another vector."""
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: 'Vector3D') -> 'Vector3D':
        """Calculate cross product with another vector."""
        return Vector3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )

    def __add__(self, other: 'Vector3D') -> 'Vector3D':
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: 'Vector3D') -> 'Vector3D':
        return Vector3D(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> 'Vector3D':
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)


@dataclass
class TensionVector:
    """Represents a tension force vector with magnitude and direction."""
    magnitude: float = 0.0
    direction: Vector3D = field(default_factory=Vector3D)
    source: TensionSource = TensionSource.OBLIGATION_LOAD
    decay_rate: float = 0.05
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def apply_decay(self, dt: float):
        """Apply temporal decay to tension magnitude."""
        self.magnitude *= (1.0 - self.decay_rate * dt)
        self.magnitude = max(0.0, self.magnitude)

    def combine(self, other: 'TensionVector') -> 'TensionVector':
        """Combine this tension vector with another."""
        new_magnitude = np.sqrt(self.magnitude**2 + other.magnitude**2)
        new_direction = (self.direction * self.magnitude + other.direction * other.magnitude).normalize()
        return TensionVector(
            magnitude=new_magnitude,
            direction=new_direction,
            source=self.source,  # Keep primary source
            decay_rate=max(self.decay_rate, other.decay_rate)
        )


@dataclass
class ActorState:
    """Complete state representation of an actor."""
    actor_id: int
    name: str

    # Core attributes
    base_capacity: float
    current_capacity: float
    resilience: float

    # Tension state
    current_tension: float = 0.0
    tension_threshold: float = 5.0
    tension_vectors: List[TensionVector] = field(default_factory=list)

    # Identity state
    identity_coherence: float = 1.0
    identity_strain: float = 0.0
    role_coherence_matrix: Dict[int, float] = field(default_factory=dict)

    # Role management
    active_roles: Set[int] = field(default_factory=set)
    role_activations: Dict[int, float] = field(default_factory=dict)
    role_priorities: Dict[int, float] = field(default_factory=dict)

    # Performance tracking
    total_load: float = 0.0
    fulfilled_obligations: int = 0
    failed_obligations: int = 0
    adaptation_rate: float = 0.1

    # Status
    status: EntityStatus = EntityStatus.ACTIVE
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def calculate_effective_capacity(self) -> float:
        """Calculate effective capacity considering tension and coherence."""
        tension_penalty = min(0.5, self.current_tension / self.tension_threshold)
        coherence_bonus = self.identity_coherence * 0.2
        return self.base_capacity * (1.0 - tension_penalty + coherence_bonus)

    def add_tension_vector(self, vector: TensionVector):
        """Add a tension vector to the actor's tension state."""
        self.tension_vectors.append(vector)
        self._update_tension()

    def _update_tension(self):
        """Update total tension from all vectors."""
        if not self.tension_vectors:
            self.current_tension = 0.0
            return

        # Combine tension vectors using vector addition
        total_vector = Vector3D(0, 0, 0)
        max_magnitude = 0.0

        for vector in self.tension_vectors:
            total_vector = total_vector + (vector.direction * vector.magnitude)
            max_magnitude = max(max_magnitude, vector.magnitude)

        self.current_tension = total_vector.magnitude()

    def apply_tension_decay(self, dt: float):
        """Apply decay to all tension vectors."""
        self.tension_vectors = [v for v in self.tension_vectors if v.magnitude > 0.01]
        for vector in self.tension_vectors:
            vector.apply_decay(dt)
        self._update_tension()

    def update_identity_coherence(self, role_conflicts: Dict[Tuple[int, int], float]):
        """Update identity coherence based on role conflicts."""
        if not self.active_roles:
            self.identity_coherence = 1.0
            return

        total_conflict = 0.0
        conflict_pairs = 0

        for (role1, role2), conflict in role_conflicts.items():
            if role1 in self.active_roles and role2 in self.active_roles:
                total_conflict += conflict
                conflict_pairs += 1

        if conflict_pairs == 0:
            self.identity_coherence = 1.0
        else:
            avg_conflict = total_conflict / conflict_pairs
            self.identity_coherence = max(0.0, 1.0 - avg_conflict)
            self.identity_strain = avg_conflict

    def activate_role(self, role_id: int, priority: float = 1.0):
        """Activate a role for this actor."""
        self.active_roles.add(role_id)
        self.role_activations[role_id] = 1.0
        self.role_priorities[role_id] = priority

    def deactivate_role(self, role_id: int):
        """Deactivate a role for this actor."""
        self.active_roles.discard(role_id)
        self.role_activations.pop(role_id, None)
        self.role_priorities.pop(role_id, None)

    def update_role_activation(self, role_id: int, activation: float):
        """Update activation level for a specific role."""
        if role_id in self.active_roles:
            self.role_activations[role_id] = max(0.0, min(1.0, activation))

    def get_role_load_contribution(self, role_id: int) -> float:
        """Get load contribution from a specific role."""
        if role_id not in self.active_roles:
            return 0.0
        return self.role_activations.get(role_id, 0.0) * self.role_priorities.get(role_id, 1.0)


@dataclass
class RoleState:
    """Complete state representation of a role."""
    role_id: int
    name: str

    # Core attributes
    base_priority: float
    current_priority: float
    cost_factor: float
    risk_level: float

    # Activation state
    activation_level: float = 0.0
    target_activation: float = 0.0
    activation_rate: float = 0.1

    # Load state
    current_load: float = 0.0
    max_load: float = 5.0
    load_distribution: Dict[int, float] = field(default_factory=dict)  # obligation_id -> load

    # Tension contribution
    tension_contribution: float = 0.0
    stability_index: float = 1.0

    # Context influences
    context_modifiers: Dict[int, float] = field(default_factory=dict)  # context_id -> modifier
    pressure_boost: float = 0.0

    # Performance metrics
    fulfillment_rate: float = 1.0
    conflict_count: int = 0
    spillover_events: int = 0

    # Status
    status: EntityStatus = EntityStatus.ACTIVE
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def update_activation(self, dt: float):
        """Update activation level towards target."""
        if abs(self.activation_level - self.target_activation) < 0.01:
            self.activation_level = self.target_activation
        else:
            delta = (self.target_activation - self.activation_level) * self.activation_rate * dt
            self.activation_level += delta
            self.activation_level = max(0.0, min(1.0, self.activation_level))

    def calculate_effective_priority(self) -> float:
        """Calculate effective priority considering context influences."""
        base_priority = self.base_priority
        context_boost = sum(self.context_modifiers.values())
        pressure_effect = self.pressure_boost * 0.2

        effective = base_priority + context_boost + pressure_effect
        return max(0.0, min(1.0, effective))

    def add_load(self, obligation_id: int, load: float):
        """Add load from an obligation."""
        self.load_distribution[obligation_id] = load
        self.current_load = sum(self.load_distribution.values())
        self._update_stability()

    def remove_load(self, obligation_id: int):
        """Remove load from an obligation."""
        self.load_distribution.pop(obligation_id, None)
        self.current_load = sum(self.load_distribution.values())
        self._update_stability()

    def _update_stability(self):
        """Update stability index based on current load."""
        if self.max_load == 0:
            self.stability_index = 1.0
            return

        load_ratio = self.current_load / self.max_load
        if load_ratio <= 1.0:
            self.stability_index = 1.0 - (load_ratio * 0.2)  # Slight degradation
        else:
            overload_ratio = load_ratio - 1.0
            self.stability_index = max(0.1, 1.0 - (overload_ratio * 0.5))

    def apply_context_influence(self, context_id: int, modifier: float):
        """Apply context influence to this role."""
        self.context_modifiers[context_id] = modifier
        self.pressure_boost = sum(self.context_modifiers.values())

    def calculate_tension_contribution(self) -> float:
        """Calculate tension contribution from this role."""
        load_contribution = (self.current_load / self.max_load) if self.max_load > 0 else 0.0
        instability_contribution = (1.0 - self.stability_index) * 0.3
        conflict_contribution = min(1.0, self.conflict_count * 0.1)

        self.tension_contribution = (load_contribution + instability_contribution + conflict_contribution) * self.activation_level
        return self.tension_contribution


@dataclass
class ObligationState:
    """Complete state representation of an obligation."""
    obligation_id: int
    name: str

    # Core attributes
    base_load: float
    current_load: float
    deadline_steps: Optional[int]
    fulfillment_cost: float
    priority_boost: float

    # Progress state
    completion_status: float = 0.0
    time_remaining: Optional[int] = None
    progress_rate: float = 0.0

    # Tension generation
    tension_generated: float = 0.0
    spillover_risk: float = 0.1
    escalation_factor: float = 1.0

    # Assignment state
    assigned_roles: Set[int] = field(default_factory=set)
    load_distribution: Dict[int, float] = field(default_factory=dict)  # role_id -> load_fraction

    # Performance tracking
    fulfillment_attempts: int = 0
    successful_fulfillments: int = 0
    failure_count: int = 0

    # Status
    status: EntityStatus = EntityStatus.ACTIVE
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def initialize(self, current_step: int):
        """Initialize obligation state."""
        self.time_remaining = self.deadline_steps
        self.current_load = self.base_load

    def update_progress(self, dt: float):
        """Update obligation progress."""
        if self.time_remaining is not None:
            self.time_remaining -= dt
            if self.time_remaining <= 0:
                self.time_remaining = 0

        # Progress based on assigned roles and their activation
        total_assigned_load = sum(self.load_distribution.values())
        if total_assigned_load > 0:
            effective_progress = sum(
                load_fraction * 0.1 * dt  # Base progress rate
                for load_fraction in self.load_distribution.values()
            )
            self.completion_status = min(1.0, self.completion_status + effective_progress)

    def calculate_tension_impact(self) -> float:
        """Calculate tension impact of this obligation."""
        # Base tension from load
        load_tension = self.current_load * 0.2

        # Deadline pressure
        deadline_tension = 0.0
        if self.time_remaining is not None and self.deadline_steps is not None:
            time_ratio = self.time_remaining / self.deadline_steps
            if time_ratio < 0.3:  # Critical deadline
                deadline_tension = (1.0 - time_ratio) * 2.0

        # Completion pressure
        completion_tension = (1.0 - self.completion_status) * 0.5

        # Failure history
        failure_tension = self.failure_count * 0.3

        self.tension_generated = (load_tension + deadline_tension + completion_tension + failure_tension) * self.escalation_factor
        return self.tension_generated

    def check_fulfillment(self) -> bool:
        """Check if obligation is fulfilled."""
        self.fulfillment_attempts += 1

        # Simple fulfillment check based on completion status and time
        time_factor = 1.0
        if self.time_remaining is not None and self.deadline_steps is not None:
            time_factor = max(0.1, self.time_remaining / self.deadline_steps)

        fulfillment_probability = self.completion_status * time_factor

        fulfilled = np.random.random() < fulfillment_probability
        if fulfilled:
            self.successful_fulfillments += 1
            self.status = EntityStatus.ACTIVE
        else:
            self.failure_count += 1
            # Risk of degradation
            if self.failure_count > 3:
                self.status = EntityStatus.DEGRADED

        return fulfilled

    def distribute_load(self, role_ids: List[int]):
        """Distribute obligation load across assigned roles."""
        self.assigned_roles = set(role_ids)
        if role_ids:
            load_per_role = self.current_load / len(role_ids)
            self.load_distribution = {role_id: load_per_role for role_id in role_ids}
        else:
            self.load_distribution = {}


@dataclass
class ContextState:
    """Complete state representation of a context."""
    context_id: int
    name: str

    # Core attributes
    base_pressure: float
    current_intensity: float
    duration_steps: Optional[int]
    activation_probability: float
    decay_rate: float

    # Activation state
    is_active: bool = False
    activation_step: int = 0
    deactivation_step: Optional[int] = None
    time_active: int = 0

    # Influence state
    role_modifiers: Dict[int, float] = field(default_factory=dict)  # role_id -> pressure_modifier
    obligation_modifiers: Dict[int, float] = field(default_factory=dict)  # obligation_id -> load_modifier

    # Performance tracking
    activation_count: int = 0
    total_pressure_applied: float = 0.0

    # Status
    status: EntityStatus = EntityStatus.INACTIVE
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def update_intensity(self, dt: float):
        """Update context intensity over time."""
        if not self.is_active:
            if self.current_intensity > 0:
                self.current_intensity *= (1.0 - self.decay_rate * dt)
                self.current_intensity = max(0.0, self.current_intensity)
            return

        self.time_active += dt

        # Check for deactivation
        if self.duration_steps is not None and self.time_active >= self.duration_steps:
            self.deactivate()
            return

        # Maintain or slightly vary intensity while active
        target_intensity = self.base_pressure * (0.8 + 0.4 * np.random.random())
        intensity_diff = target_intensity - self.current_intensity
        self.current_intensity += intensity_diff * 0.1 * dt

    def activate(self, current_step: int):
        """Activate this context."""
        self.is_active = True
        self.activation_step = current_step
        self.activation_count += 1
        self.time_active = 0
        self.current_intensity = self.base_pressure
        self.status = EntityStatus.ACTIVE

    def deactivate(self):
        """Deactivate this context."""
        self.is_active = False
        self.deactivation_step = self.activation_step + self.time_active
        self.status = EntityStatus.INACTIVE

    def apply_influence(self, role_id: int, modifier: float):
        """Apply pressure modifier to a role."""
        self.role_modifiers[role_id] = modifier
        self.total_pressure_applied += abs(modifier)

    def get_role_pressure(self, role_id: int) -> float:
        """Get pressure applied to a specific role."""
        if not self.is_active:
            return 0.0
        return self.role_modifiers.get(role_id, 0.0) * self.current_intensity


@dataclass
class ConflictState:
    """Representation of a conflict between entities."""
    conflict_id: str
    conflict_type: ConflictType

    # Involved entities
    actor_id: int
    primary_entity_id: int  # role or obligation ID
    secondary_entity_id: int  # role or obligation ID

    # Conflict metrics
    intensity: float = 0.0
    resolution_probability: float = 0.0
    escalation_rate: float = 0.1

    # Resolution state
    resolved: bool = False
    resolution_step: Optional[int] = None
    spillover_effects: List[int] = field(default_factory=list)  # affected entity IDs

    # Historical tracking
    peak_intensity: float = 0.0
    duration_steps: int = 0
    tension_generated: float = 0.0

    # Status
    status: EntityStatus = EntityStatus.ACTIVE
    created_at: datetime = field(default_factory=datetime.utcnow)

    def update_intensity(self, dt: float):
        """Update conflict intensity."""
        if self.resolved:
            self.intensity *= (1.0 - 0.2 * dt)  # Decay resolved conflicts
            if self.intensity < 0.01:
                self.status = EntityStatus.INACTIVE
        else:
            self.intensity += self.escalation_rate * dt
            self.peak_intensity = max(self.peak_intensity, self.intensity)
            self.duration_steps += dt

    def attempt_resolution(self) -> bool:
        """Attempt to resolve the conflict."""
        resolution_chance = self.resolution_probability / (1.0 + self.intensity)
        resolved = np.random.random() < resolution_chance

        if resolved:
            self.resolved = True
            self.resolution_step = self.duration_steps
            self.status = EntityStatus.INACTIVE

        return resolved

    def generate_spillover(self) -> List[int]:
        """Generate spillover effects to other entities."""
        if not self.resolved and self.intensity > 0.8:
            spillover_count = min(3, int(self.intensity * 2))
            # In a real implementation, this would identify related entities
            self.spillover_effects = list(range(spillover_count))
            return self.spillover_effects
        return []


@dataclass
class SimulationState:
    """Complete state of a running simulation."""
    simulation_id: str
    name: str

    # Entity states
    actor_state: ActorState
    role_states: Dict[int, RoleState] = field(default_factory=dict)

    # Timing
    current_step: int = 0
    dt: float = 1.0
    max_steps: int = 1000
    obligation_states: Dict[int, ObligationState] = field(default_factory=dict)
    context_states: Dict[int, ContextState] = field(default_factory=dict)

    # Conflict tracking
    active_conflicts: Dict[str, ConflictState] = field(default_factory=dict)
    resolved_conflicts: List[ConflictState] = field(default_factory=list)

    # Global metrics
    total_tension: float = 0.0
    average_coherence: float = 1.0
    conflict_count: int = 0
    spillover_events: int = 0

    # Performance tracking
    computation_times: List[float] = field(default_factory=list)
    memory_usage: List[float] = field(default_factory=list)

    # Status
    status: str = "initialized"
    start_time: Optional[datetime] = None
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def initialize(self):
        """Initialize simulation state."""
        self.start_time = datetime.utcnow()
        self.status = "running"

        # Initialize obligation deadlines
        for obligation in self.obligation_states.values():
            obligation.initialize(self.current_step)

    def step(self) -> bool:
        """Execute one simulation step. Returns True if simulation should continue."""
        if self.current_step >= self.max_steps:
            self.status = "completed"
            return False

        step_start = datetime.utcnow()

        try:
            # Update contexts
            for context in self.context_states.values():
                context.update_intensity(self.dt)

            # Update obligations
            for obligation in self.obligation_states.values():
                obligation.update_progress(self.dt)

            # Update roles
            for role in self.role_states.values():
                role.update_activation(self.dt)

            # Update actor
            self.actor_state.apply_tension_decay(self.dt)

            # Calculate conflicts and tension
            self._calculate_conflicts()
            self._update_global_metrics()

            self.current_step += 1
            self.last_updated = datetime.utcnow()

            # Track performance
            step_time = (datetime.utcnow() - step_start).total_seconds() * 1000
            self.computation_times.append(step_time)

            return True

        except Exception as e:
            self.status = "failed"
            raise e

    def _calculate_conflicts(self):
        """Calculate conflicts between roles and obligations."""
        # Role-role conflicts
        role_ids = list(self.role_states.keys())
        for i, role1_id in enumerate(role_ids):
            for role2_id in role_ids[i+1:]:
                conflict_intensity = self._calculate_role_conflict(role1_id, role2_id)
                if conflict_intensity > 0.1:
                    conflict_id = f"role_conflict_{role1_id}_{role2_id}_{self.current_step}"
                    conflict = ConflictState(
                        conflict_id=conflict_id,
                        conflict_type=ConflictType.PRIORITY_CLASH,
                        actor_id=self.actor_state.actor_id,
                        primary_entity_id=role1_id,
                        secondary_entity_id=role2_id,
                        intensity=conflict_intensity
                    )
                    self.active_conflicts[conflict_id] = conflict
                    self.conflict_count += 1

        # Update existing conflicts
        resolved_conflicts = []
        for conflict in self.active_conflicts.values():
            conflict.update_intensity(self.dt)
            if conflict.status == EntityStatus.INACTIVE:
                resolved_conflicts.append(conflict.conflict_id)

        for conflict_id in resolved_conflicts:
            conflict = self.active_conflicts.pop(conflict_id)
            self.resolved_conflicts.append(conflict)

    def _calculate_role_conflict(self, role1_id: int, role2_id: int) -> float:
        """Calculate conflict intensity between two roles."""
        role1 = self.role_states[role1_id]
        role2 = self.role_states[role2_id]

        # Priority conflict
        priority_diff = abs(role1.calculate_effective_priority() - role2.calculate_effective_priority())
        priority_conflict = priority_diff * role1.activation_level * role2.activation_level

        # Load conflict (competing for same resources)
        load_overlap = min(role1.current_load, role2.current_load) / max(role1.max_load, role2.max_load, 1.0)

        # Context pressure conflict
        context_conflict = 0.0
        for context in self.context_states.values():
            pressure1 = context.get_role_pressure(role1_id)
            pressure2 = context.get_role_pressure(role2_id)
            context_conflict += abs(pressure1 - pressure2) * context.current_intensity

        total_conflict = (priority_conflict * 0.4 + load_overlap * 0.3 + context_conflict * 0.3)
        return min(1.0, total_conflict)

    def _update_global_metrics(self):
        """Update global simulation metrics."""
        # Total tension
        role_tensions = [role.calculate_tension_contribution() for role in self.role_states.values()]
        obligation_tensions = [obl.calculate_tension_impact() for obl in self.obligation_states.values()]
        conflict_tensions = [conflict.intensity * 0.5 for conflict in self.active_conflicts.values()]

        self.total_tension = sum(role_tensions + obligation_tensions + conflict_tensions)

        # Average coherence
        if self.role_states:
            self.average_coherence = sum(role.stability_index for role in self.role_states.values()) / len(self.role_states)
        else:
            self.average_coherence = 1.0

    def get_snapshot(self) -> Dict[str, Any]:
        """Get a complete snapshot of current simulation state."""
        return {
            "simulation_id": self.simulation_id,
            "step": self.current_step,
            "timestamp": self.last_updated.isoformat(),
            "actor": {
                "tension": self.actor_state.current_tension,
                "coherence": self.actor_state.identity_coherence,
                "capacity": self.actor_state.calculate_effective_capacity(),
                "active_roles": len(self.actor_state.active_roles)
            },
            "roles": {
                role_id: {
                    "activation": role.activation_level,
                    "load": role.current_load,
                    "tension": role.tension_contribution,
                    "stability": role.stability_index
                }
                for role_id, role in self.role_states.items()
            },
            "obligations": {
                obl_id: {
                    "completion": obl.completion_status,
                    "tension": obl.tension_generated,
                    "time_remaining": obl.time_remaining
                }
                for obl_id, obl in self.obligation_states.items()
            },
            "contexts": {
                ctx_id: {
                    "active": ctx.is_active,
                    "intensity": ctx.current_intensity
                }
                for ctx_id, ctx in self.context_states.items()
            },
            "conflicts": {
                "active": len(self.active_conflicts),
                "total": self.conflict_count
            },
            "metrics": {
                "total_tension": self.total_tension,
                "average_coherence": self.average_coherence,
                "spillover_events": self.spillover_events
            }
        }
