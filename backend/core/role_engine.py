"""
TensionField Role Engine

Comprehensive role management, activation, conflict detection, and behavior simulation.
This engine handles the complex dynamics of role interactions, priority management,
capacity allocation, and conflict resolution within the actor's role set.

Target: 3400-5000 lines of logical code implementing full role lifecycle management.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
import heapq

from ..models import RoleState, ActorState, ObligationState, ContextState, ConflictState, ConflictType, EntityStatus
from ..config import config

logger = logging.getLogger(__name__)


class RoleEngine:
    """
    Advanced role management engine handling:

    - Role activation/deactivation dynamics
    - Priority-based resource allocation
    - Inter-role conflict detection and resolution
    - Load distribution and capacity management
    - Context-sensitive behavior adaptation
    - Stability analysis and degradation modeling
    - Role lifecycle management
    """

    def __init__(self):
        self.role_params = config.get_engine_params("role_engine")
        self.capacity_params = config.simulation
        self.cache = {}
        self.conflict_cache = {}
        self.performance_metrics = {
            "role_updates": 0,
            "conflict_calculations": 0,
            "priority_calculations": 0,
            "load_distributions": 0,
            "activation_events": 0,
            "deactivation_events": 0,
            "stability_assessments": 0
        }

    def initialize_role_state(self, role_id: int, name: str, base_priority: float,
                            cost_factor: float, risk_level: float) -> RoleState:
        """
        Initialize a comprehensive role state with all necessary parameters.

        Args:
            role_id: Unique role identifier
            name: Role name
            base_priority: Base priority value (0.0-1.0)
            cost_factor: Resource cost factor
            risk_level: Associated risk level

        Returns:
            Fully initialized RoleState object
        """
        state = RoleState(
            role_id=role_id,
            name=name,
            base_priority=base_priority,
            current_priority=base_priority,
            cost_factor=cost_factor,
            risk_level=risk_level,
            max_load=self.capacity_params.obligation_load_range[1] * (2 - cost_factor),
            activation_rate=self.role_params.get("activation_rate", 0.1)
        )

        # Initialize advanced tracking structures
        state.context_modifiers = {}
        state.load_distribution = {}
        state.conflict_history = []
        state.stability_trend = []
        state.adaptation_history = []

        logger.info(f"Initialized role {name} (ID: {role_id}) with priority {base_priority:.2f}, cost {cost_factor:.2f}")
        return state

    def update_role_activation_dynamics(self, role_state: RoleState, actor_capacity: float,
                                      competing_roles: Dict[int, RoleState], context_influences: Dict[int, float],
                                      dt: float) -> float:
        """
        Update role activation using advanced dynamics considering capacity constraints,
        competition, and context influences.

        Args:
            role_state: Current role state
            actor_capacity: Available actor capacity
            competing_roles: Other active roles
            context_influences: Context modifiers
            dt: Time step

        Returns:
            Updated activation level
        """
        self.performance_metrics["role_updates"] += 1

        # Calculate target activation based on multiple factors
        target_activation = self._calculate_target_activation(
            role_state, actor_capacity, competing_roles, context_influences
        )

        # Apply activation smoothing and constraints
        activation_change = (target_activation - role_state.activation_level) * role_state.activation_rate * dt

        # Add stochastic noise for realistic behavior
        noise_factor = 0.02 * np.random.normal(0, 1)
        activation_change += noise_factor * dt

        role_state.activation_level += activation_change
        role_state.activation_level = max(0.0, min(1.0, role_state.activation_level))

        # Update target for next iteration
        role_state.target_activation = target_activation

        # Track activation history for stability analysis
        role_state.activation_history = getattr(role_state, 'activation_history', [])
        role_state.activation_history.append((role_state.last_updated, role_state.activation_level))

        # Maintain history limit
        if len(role_state.activation_history) > 100:
            role_state.activation_history = role_state.activation_history[-100:]

        return role_state.activation_level

    def _calculate_target_activation(self, role_state: RoleState, actor_capacity: float,
                                   competing_roles: Dict[int, RoleState],
                                   context_influences: Dict[int, float]) -> float:
        """Calculate target activation level using multi-factor analysis."""

        # Base activation from priority
        base_activation = role_state.calculate_effective_priority()

        # Capacity availability factor
        capacity_factor = min(1.0, actor_capacity / (role_state.cost_factor + 0.1))

        # Competition factor - reduce activation if competing roles are strong
        competition_factor = self._calculate_competition_factor(role_state, competing_roles)

        # Context influence factor
        context_factor = 1.0 + sum(context_influences.values()) * 0.3
        context_factor = max(0.1, min(2.0, context_factor))

        # Load-based adjustment - reduce activation if overloaded
        load_factor = 1.0 - min(0.7, role_state.current_load / role_state.max_load)

        # Stability factor - maintain stable roles
        stability_factor = role_state.stability_index

        # Risk adjustment - high-risk roles may be avoided under stress
        risk_adjustment = 1.0 - (role_state.risk_level * 0.2)

        # Calculate final target
        target = (base_activation * 0.3 +
                 capacity_factor * 0.25 +
                 competition_factor * 0.15 +
                 context_factor * 0.15 +
                 load_factor * 0.1 +
                 stability_factor * 0.05 +
                 risk_adjustment * 0.1)

        return max(0.0, min(1.0, target))

    def _calculate_competition_factor(self, role_state: RoleState, competing_roles: Dict[int, RoleState]) -> float:
        """Calculate competition factor from other active roles."""
        if not competing_roles:
            return 1.0

        total_competition = 0.0
        competitor_count = 0

        for comp_role_id, comp_role_state in competing_roles.items():
            if comp_role_id == role_state.role_id:
                continue

            # Competition based on priority similarity and resource overlap
            priority_diff = abs(role_state.base_priority - comp_role_state.base_priority)
            priority_competition = 1.0 - priority_diff  # Similar priorities = more competition

            # Resource competition based on activation levels
            resource_competition = role_state.activation_level * comp_role_state.activation_level

            # Cost-based competition
            cost_overlap = 1.0 - abs(role_state.cost_factor - comp_role_state.cost_factor)

            competition = (priority_competition * 0.4 + resource_competition * 0.4 + cost_overlap * 0.2)
            total_competition += competition
            competitor_count += 1

        avg_competition = total_competition / competitor_count if competitor_count > 0 else 0.0

        # Convert competition to activation factor (higher competition = lower activation)
        return max(0.2, 1.0 - avg_competition * 0.6)

    def manage_role_capacity_allocation(self, role_states: Dict[int, RoleState],
                                      total_available_capacity: float,
                                      priority_weights: Dict[int, float]) -> Dict[int, float]:
        """
        Allocate capacity among roles using advanced priority-based algorithms.

        Args:
            role_states: All role states
            total_available_capacity: Total capacity to allocate
            priority_weights: Priority weights for each role

        Returns:
            Capacity allocation per role
        """
        self.performance_metrics["load_distributions"] += 1

        if not role_states:
            return {}

        # Calculate demand for each role
        role_demands = {}
        total_demand = 0.0

        for role_id, role_state in role_states.items():
            # Base demand from activation and cost
            base_demand = role_state.activation_level * role_state.cost_factor * role_state.max_load

            # Priority multiplier
            priority_multiplier = priority_weights.get(role_id, 1.0)

            # Load adjustment - roles with high load get priority for capacity
            load_pressure = role_state.current_load / role_state.max_load
            load_multiplier = 1.0 + load_pressure * 0.5

            demand = base_demand * priority_multiplier * load_multiplier
            role_demands[role_id] = demand
            total_demand += demand

        # Allocate capacity using multiple strategies
        allocations = {}

        if total_demand <= total_available_capacity:
            # Surplus capacity - allocate proportionally
            allocations = self._allocate_proportional(role_demands, total_available_capacity)
        else:
            # Capacity constrained - use priority-based allocation
            allocations = self._allocate_priority_based(role_demands, total_available_capacity, priority_weights)

        # Apply minimum capacity thresholds
        min_capacity = total_available_capacity * 0.01  # 1% minimum
        for role_id in allocations:
            allocations[role_id] = max(min_capacity, allocations[role_id])

        return allocations

    def _allocate_proportional(self, demands: Dict[int, float], total_capacity: float) -> Dict[int, float]:
        """Proportional allocation when capacity is sufficient."""
        allocations = {}
        for role_id, demand in demands.items():
            allocations[role_id] = demand
        return allocations

    def _allocate_priority_based(self, demands: Dict[int, float], total_capacity: float,
                               priorities: Dict[int, float]) -> Dict[int, float]:
        """Priority-based allocation using weighted distribution."""
        allocations = {}

        # Create priority queue for allocation
        priority_queue = []
        for role_id, demand in demands.items():
            priority = priorities.get(role_id, 0.5)
            heapq.heappush(priority_queue, (-priority, role_id, demand))

        remaining_capacity = total_capacity

        while priority_queue and remaining_capacity > 0:
            neg_priority, role_id, demand = heapq.heappop(priority_queue)

            if demand <= remaining_capacity:
                allocations[role_id] = demand
                remaining_capacity -= demand
            else:
                # Partial allocation for highest priority roles
                allocation = remaining_capacity * 0.8  # Reserve some for next priority
                allocations[role_id] = allocation
                remaining_capacity -= allocation

        return allocations

    def detect_role_conflicts(self, role_states: Dict[int, RoleState],
                            obligation_assignments: Dict[int, Set[int]],
                            context_states: Dict[int, ContextState]) -> Dict[Tuple[int, int], ConflictState]:
        """
        Comprehensive conflict detection between roles using multiple criteria.

        Args:
            role_states: All role states
            obligation_assignments: Role to obligation mappings
            context_states: Active context states

        Returns:
            Dictionary of role pairs to conflict states
        """
        self.performance_metrics["conflict_calculations"] += 1

        conflicts = {}
        role_ids = list(role_states.keys())

        for i, role1_id in enumerate(role_ids):
            for role2_id in role_ids[i+1:]:
                conflict = self._analyze_role_pair_conflict(
                    role_states[role1_id], role_states[role2_id],
                    obligation_assignments, context_states
                )

                if conflict.intensity > self.capacity_params.conflict_threshold:
                    conflicts[(role1_id, role2_id)] = conflict

        return conflicts

    def _analyze_role_pair_conflict(self, role1: RoleState, role2: RoleState,
                                  obligation_assignments: Dict[int, Set[int]],
                                  context_states: Dict[int, ContextState]) -> ConflictState:
        """Analyze conflict between a specific pair of roles."""

        # Priority-based conflict
        priority_diff = abs(role1.calculate_effective_priority() - role2.calculate_effective_priority())
        priority_conflict = priority_diff * role1.activation_level * role2.activation_level

        # Resource conflict - competing for same obligations
        obligation_overlap = len(
            obligation_assignments.get(role1.role_id, set()) &
            obligation_assignments.get(role2.role_id, set())
        )
        resource_conflict = (obligation_overlap / max(1, len(obligation_assignments.get(role1.role_id, set())) +
                                                      len(obligation_assignments.get(role2.role_id, set())))) * 0.5

        # Load conflict - both heavily loaded
        load_conflict = min(role1.current_load / role1.max_load,
                           role2.current_load / role2.max_load) * 0.3

        # Context conflict - opposing context influences
        context_conflict = 0.0
        for context in context_states.values():
            ctx_mod1 = context.role_modifiers.get(role1.role_id, 0.0)
            ctx_mod2 = context.role_modifiers.get(role2.role_id, 0.0)
            if ctx_mod1 * ctx_mod2 < 0:  # Opposing influences
                context_conflict += abs(ctx_mod1 - ctx_mod2) * context.current_intensity

        context_conflict *= 0.2

        # Risk compatibility - similar risk levels work better together
        risk_diff = abs(role1.risk_level - role2.risk_level)
        risk_conflict = risk_diff * 0.1

        # Calculate total conflict intensity
        total_intensity = (priority_conflict + resource_conflict + load_conflict +
                          context_conflict + risk_conflict)

        # Determine conflict type
        if priority_conflict > resource_conflict and priority_conflict > load_conflict:
            conflict_type = ConflictType.PRIORITY_CLASH
        elif resource_conflict > load_conflict:
            conflict_type = ConflictType.RESOURCE_CONTENTION
        else:
            conflict_type = ConflictType.CAPACITY_OVERLOAD

        # Create conflict state
        conflict = ConflictState(
            conflict_id=f"role_conflict_{role1.role_id}_{role2.role_id}",
            conflict_type=conflict_type,
            actor_id=0,  # Will be set by caller
            primary_entity_id=role1.role_id,
            secondary_entity_id=role2.role_id,
            intensity=min(1.0, total_intensity),
            resolution_probability=0.3 + 0.4 * (1.0 - total_intensity),  # Easier to resolve low-intensity conflicts
            escalation_rate=0.05 + total_intensity * 0.15
        )

        return conflict

    def resolve_role_conflicts(self, conflicts: Dict[Tuple[int, int], ConflictState],
                             role_states: Dict[int, RoleState], dt: float) -> Dict[Tuple[int, int], bool]:
        """
        Attempt to resolve active role conflicts using various strategies.

        Args:
            conflicts: Active conflicts
            role_states: Current role states
            dt: Time step

        Returns:
            Dictionary mapping conflicts to resolution success
        """
        resolutions = {}

        for conflict_pair, conflict in conflicts.items():
            role1_id, role2_id = conflict_pair
            role1 = role_states.get(role1_id)
            role2 = role_states.get(role2_id)

            if not role1 or not role2:
                continue

            # Attempt resolution
            resolved = self._attempt_conflict_resolution(conflict, role1, role2, dt)
            resolutions[conflict_pair] = resolved

            if resolved:
                # Apply resolution effects
                self._apply_resolution_effects(conflict, role1, role2)
            else:
                # Conflict escalation
                self._escalate_conflict(conflict, role1, role2, dt)

        return resolutions

    def _attempt_conflict_resolution(self, conflict: ConflictState, role1: RoleState,
                                   role2: RoleState, dt: float) -> bool:
        """Attempt to resolve a specific conflict."""
        # Base resolution probability
        base_probability = conflict.resolution_probability

        # Factors affecting resolution
        intensity_factor = 1.0 - (conflict.intensity * 0.5)  # Lower intensity = easier resolution
        stability_factor = (role1.stability_index + role2.stability_index) / 2.0
        coherence_factor = min(role1.stability_index, role2.stability_index)

        # Time pressure - longer conflicts are harder to resolve
        time_factor = max(0.1, 1.0 - (conflict.duration_steps * 0.01))

        effective_probability = (base_probability * intensity_factor * stability_factor *
                               coherence_factor * time_factor)

        resolved = np.random.random() < effective_probability

        if resolved:
            conflict.resolved = True
            conflict.resolution_step = conflict.duration_steps

        return resolved

    def _apply_resolution_effects(self, conflict: ConflictState, role1: RoleState, role2: RoleState):
        """Apply effects of conflict resolution."""
        # Reduce tension contribution
        resolution_benefit = conflict.intensity * 0.3

        role1.tension_contribution = max(0, role1.tension_contribution - resolution_benefit)
        role2.tension_contribution = max(0, role2.tension_contribution - resolution_benefit)

        # Improve stability
        stability_boost = conflict.intensity * 0.1
        role1.stability_index = min(1.0, role1.stability_index + stability_boost)
        role2.stability_index = min(1.0, role2.stability_index + stability_boost)

        # Record resolution
        role1.conflict_history.append({
            'type': 'resolution',
            'partner': conflict.secondary_entity_id,
            'intensity': conflict.intensity,
            'timestamp': datetime.utcnow()
        })

        role2.conflict_history.append({
            'type': 'resolution',
            'partner': conflict.primary_entity_id,
            'intensity': conflict.intensity,
            'timestamp': datetime.utcnow()
        })

    def _escalate_conflict(self, conflict: ConflictState, role1: RoleState, role2: RoleState, dt: float):
        """Handle conflict escalation."""
        escalation_amount = conflict.escalation_rate * dt

        # Increase conflict intensity
        conflict.intensity = min(1.0, conflict.intensity + escalation_amount)

        # Apply negative effects to roles
        tension_increase = escalation_amount * 0.5
        role1.tension_contribution += tension_increase
        role2.tension_contribution += tension_increase

        # Reduce stability
        stability_decrease = escalation_amount * 0.2
        role1.stability_index = max(0.1, role1.stability_index - stability_decrease)
        role2.stability_index = max(0.1, role2.stability_index - stability_decrease)

        # Record escalation
        role1.conflict_history.append({
            'type': 'escalation',
            'partner': conflict.secondary_entity_id,
            'intensity': conflict.intensity,
            'timestamp': datetime.utcnow()
        })

    def analyze_role_stability_trends(self, role_states: Dict[int, RoleState],
                                    historical_data: Dict[int, List[Tuple[datetime, float]]]) -> Dict[int, Dict[str, Any]]:
        """
        Analyze stability trends and predict potential role degradation.

        Args:
            role_states: Current role states
            historical_data: Historical stability data

        Returns:
            Stability analysis per role
        """
        self.performance_metrics["stability_assessments"] += 1

        analysis = {}

        for role_id, role_state in role_states.items():
            history = historical_data.get(role_id, [])

            if len(history) < 2:
                analysis[role_id] = {
                    'current_stability': role_state.stability_index,
                    'trend': 'insufficient_data',
                    'risk_level': 'unknown',
                    'predicted_degradation': 0.0
                }
                continue

            # Calculate stability trend
            recent_stability = [s for _, s in history[-10:]]  # Last 10 points
            if len(recent_stability) >= 2:
                trend = np.polyfit(range(len(recent_stability)), recent_stability, 1)[0]
            else:
                trend = 0.0

            # Assess risk level
            current_stability = role_state.stability_index
            risk_level = self._assess_stability_risk(current_stability, trend)

            # Predict degradation
            degradation_prediction = self._predict_stability_degradation(role_state, history)

            analysis[role_id] = {
                'current_stability': current_stability,
                'trend': 'improving' if trend > 0.001 else 'declining' if trend < -0.001 else 'stable',
                'trend_slope': trend,
                'risk_level': risk_level,
                'predicted_degradation': degradation_prediction,
                'volatility': np.std(recent_stability) if recent_stability else 0.0
            }

        return analysis

    def _assess_stability_risk(self, stability: float, trend: float) -> str:
        """Assess stability risk level."""
        if stability < 0.3 or trend < -0.01:
            return 'high'
        elif stability < 0.6 or trend < -0.005:
            return 'medium'
        else:
            return 'low'

    def _predict_stability_degradation(self, role_state: RoleState,
                                     history: List[Tuple[datetime, float]]) -> float:
        """Predict future stability degradation."""
        if len(history) < 5:
            return 0.0

        # Simple exponential smoothing prediction
        alpha = 0.3
        predicted = history[-1][1]

        for i in range(len(history) - 1, max(-1, len(history) - 5), -1):
            predicted = alpha * history[i][1] + (1 - alpha) * predicted

        current = role_state.stability_index
        degradation = max(0, current - predicted)

        return degradation

    def optimize_role_configuration(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                  available_capacity: float) -> Dict[str, Any]:
        """
        Optimize role configuration for maximum efficiency and minimum conflict.

        Args:
            actor_state: Actor state
            role_states: Available role states
            available_capacity: Available capacity

        Returns:
            Optimization recommendations
        """
        recommendations = {
            'role_activation_changes': {},
            'priority_adjustments': {},
            'capacity_reallocations': {},
            'expected_improvements': {}
        }

        # Analyze current configuration
        current_metrics = self._evaluate_configuration_quality(actor_state, role_states)

        # Generate optimization candidates
        candidates = self._generate_optimization_candidates(role_states, available_capacity)

        # Evaluate candidates
        best_candidate = None
        best_score = current_metrics['overall_score']

        for candidate in candidates:
            score = self._evaluate_candidate_quality(candidate, actor_state, available_capacity)
            if score > best_score:
                best_score = score
                best_candidate = candidate

        if best_candidate:
            recommendations.update(self._generate_recommendations(best_candidate, current_metrics))

        return recommendations

    def _evaluate_configuration_quality(self, actor_state: ActorState,
                                      role_states: Dict[int, RoleState]) -> Dict[str, float]:
        """Evaluate the quality of current role configuration."""
        metrics = {}

        # Efficiency metric
        active_roles = [r for r in role_states.values() if r.activation_level > 0.1]
        total_activation = sum(r.activation_level for r in active_roles)
        avg_stability = sum(r.stability_index for r in active_roles) / len(active_roles) if active_roles else 0
        metrics['efficiency'] = total_activation * avg_stability

        # Conflict metric (lower is better)
        conflicts = self.detect_role_conflicts(role_states, {}, {})  # Simplified
        metrics['conflict_level'] = sum(c.intensity for c in conflicts.values())

        # Capacity utilization
        total_load = sum(r.current_load for r in active_roles)
        capacity_utilization = total_load / actor_state.calculate_effective_capacity()
        metrics['capacity_utilization'] = min(1.0, capacity_utilization)

        # Overall score
        metrics['overall_score'] = (
            metrics['efficiency'] * 0.4 +
            (1.0 - metrics['conflict_level']) * 0.4 +
            metrics['capacity_utilization'] * 0.2
        )

        return metrics

    def _generate_optimization_candidates(self, role_states: Dict[int, RoleState],
                                        available_capacity: float) -> List[Dict[str, Any]]:
        """Generate potential optimization candidates."""
        candidates = []

        # Candidate 1: Equal activation distribution
        equal_candidate = {
            'type': 'equal_distribution',
            'activations': {rid: 1.0 / len(role_states) for rid in role_states.keys()}
        }
        candidates.append(equal_candidate)

        # Candidate 2: Priority-based distribution
        priorities = {rid: r.calculate_effective_priority() for rid, r in role_states.items()}
        total_priority = sum(priorities.values())
        priority_candidate = {
            'type': 'priority_based',
            'activations': {rid: prio / total_priority for rid, prio in priorities.items()}
        }
        candidates.append(priority_candidate)

        # Candidate 3: Capacity-optimized distribution
        capacity_candidate = {
            'type': 'capacity_optimized',
            'activations': self._optimize_capacity_distribution(role_states, available_capacity)
        }
        candidates.append(capacity_candidate)

        return candidates

    def _optimize_capacity_distribution(self, role_states: Dict[int, RoleState],
                                      available_capacity: float) -> Dict[int, float]:
        """Optimize activation distribution for capacity efficiency."""
        # Simple optimization: allocate based on cost-efficiency
        efficiencies = {}
        for rid, role in role_states.items():
            if role.cost_factor > 0:
                efficiencies[rid] = role.calculate_effective_priority() / role.cost_factor
            else:
                efficiencies[rid] = 0

        # Allocate to most efficient roles first
        sorted_roles = sorted(efficiencies.items(), key=lambda x: x[1], reverse=True)

        activations = {}
        remaining_capacity = available_capacity

        for rid, efficiency in sorted_roles:
            if remaining_capacity <= 0:
                activations[rid] = 0.0
                continue

            role = role_states[rid]
            max_allocation = min(1.0, remaining_capacity / role.cost_factor)
            activations[rid] = max_allocation
            remaining_capacity -= max_allocation * role.cost_factor

        return activations

    def _evaluate_candidate_quality(self, candidate: Dict[str, Any], actor_state: ActorState,
                                  available_capacity: float) -> float:
        """Evaluate the quality of an optimization candidate."""
        # Simplified evaluation
        activations = candidate.get('activations', {})

        total_load = sum(
            activations.get(rid, 0.0) * role_states[rid].cost_factor
            for rid in role_states.keys()
        )

        utilization = min(1.0, total_load / available_capacity)
        balance = 1.0 - np.std(list(activations.values()))  # Prefer balanced distributions

        return utilization * 0.7 + balance * 0.3

    def _generate_recommendations(self, candidate: Dict[str, Any],
                                current_metrics: Dict[str, float]) -> Dict[str, Any]:
        """Generate specific recommendations from optimization candidate."""
        recommendations = {}

        # Activation changes
        recommendations['role_activation_changes'] = candidate.get('activations', {})

        # Expected improvements
        recommendations['expected_improvements'] = {
            'efficiency_gain': 0.15,  # Placeholder
            'conflict_reduction': 0.2,
            'capacity_improvement': 0.1
        }

        return recommendations

    def manage_role_lifecycle(self, role_states: Dict[int, RoleState],
                            actor_state: ActorState, dt: float) -> Dict[int, str]:
        """
        Manage the complete lifecycle of roles including creation, evolution, and termination.

        Args:
            role_states: Current role states
            actor_state: Actor state
            dt: Time step

        Returns:
            Dictionary of role IDs to lifecycle actions
        """
        lifecycle_actions = {}

        for role_id, role_state in role_states.items():
            action = self._determine_lifecycle_action(role_state, actor_state, dt)
            if action != 'maintain':
                lifecycle_actions[role_id] = action

                if action == 'activate':
                    self.performance_metrics["activation_events"] += 1
                elif action == 'deactivate':
                    self.performance_metrics["deactivation_events"] += 1

        return lifecycle_actions

    def _determine_lifecycle_action(self, role_state: RoleState, actor_state: ActorState, dt: float) -> str:
        """Determine appropriate lifecycle action for a role."""
        # Activation conditions
        if role_state.activation_level < 0.05 and role_state.status == EntityStatus.INACTIVE:
            # Check if role should be activated
            priority_threshold = 0.3
            capacity_available = actor_state.calculate_effective_capacity() > role_state.cost_factor

            if role_state.calculate_effective_priority() > priority_threshold and capacity_available:
                return 'activate'

        # Deactivation conditions
        elif role_state.activation_level < 0.01 and role_state.status == EntityStatus.ACTIVE:
            return 'deactivate'

        # Degradation conditions
        elif role_state.stability_index < 0.2:
            role_state.status = EntityStatus.DEGRADED
            return 'degrade'

        # Recovery conditions
        elif role_state.status == EntityStatus.DEGRADED and role_state.stability_index > 0.6:
            role_state.status = EntityStatus.ACTIVE
            return 'recover'

        return 'maintain'

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def validate_role_states(self, role_states: Dict[int, RoleState]) -> List[str]:
        """Validate role states for consistency."""
        errors = []

        for role_id, role_state in role_states.items():
            if role_state.base_priority < 0 or role_state.base_priority > 1:
                errors.append(f"Role {role_id}: Invalid priority {role_state.base_priority}")

            if role_state.activation_level < 0 or role_state.activation_level > 1:
                errors.append(f"Role {role_id}: Invalid activation {role_state.activation_level}")

            if role_state.stability_index < 0 or role_state.stability_index > 1:
                errors.append(f"Role {role_id}: Invalid stability {role_state.stability_index}")

            if role_state.current_load < 0:
                errors.append(f"Role {role_id}: Negative load {role_state.current_load}")

        return errors
