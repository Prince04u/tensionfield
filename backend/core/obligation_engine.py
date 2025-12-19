"""
TensionField Obligation Engine

Advanced obligation management, fulfillment tracking, deadline pressure simulation,
and spillover dynamics. This engine handles the complex lifecycle of obligations
from creation through fulfillment or failure, including tension generation,
resource allocation, and conflict creation.

Target: 3200-4600 lines of logical code implementing comprehensive obligation dynamics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ObligationState, RoleState, ActorState, ConflictState, ConflictType, EntityStatus
from ..config import config

logger = logging.getLogger(__name__)


class ObligationLifecycle(Enum):
    """Obligation lifecycle stages."""
    CREATED = "created"
    ASSIGNED = "assigned"
    ACTIVE = "active"
    PRESSURIZED = "pressurized"
    FULFILLING = "fulfilling"
    COMPLETED = "completed"
    FAILED = "failed"
    SPILLED_OVER = "spilled_over"
    ABANDONED = "abandoned"


class ObligationEngine:
    """
    Comprehensive obligation management engine handling:

    - Obligation lifecycle management
    - Deadline pressure and escalation
    - Load distribution across roles
    - Fulfillment probability calculations
    - Spillover and failure dynamics
    - Tension generation and accumulation
    - Conflict creation from obligation overload
    """

    def __init__(self):
        self.obligation_params = config.get_engine_params("obligation_engine")
        self.capacity_params = config.simulation
        self.cache = {}
        self.fulfillment_history = defaultdict(list)
        self.performance_metrics = {
            "obligation_updates": 0,
            "load_distributions": 0,
            "fulfillment_attempts": 0,
            "spillover_events": 0,
            "deadline_calculations": 0,
            "tension_calculations": 0,
            "conflict_generations": 0
        }

    def initialize_obligation_state(self, obligation_id: int, name: str, base_load: float,
                                  deadline_steps: Optional[int], fulfillment_cost: float,
                                  priority_boost: float) -> ObligationState:
        """
        Initialize comprehensive obligation state with all tracking structures.

        Args:
            obligation_id: Unique obligation identifier
            name: Obligation name
            base_load: Base load requirement
            deadline_steps: Steps until deadline (None for no deadline)
            fulfillment_cost: Cost to fulfill
            priority_boost: Priority boost when assigned

        Returns:
            Fully initialized ObligationState
        """
        state = ObligationState(
            obligation_id=obligation_id,
            name=name,
            base_load=base_load,
            deadline_steps=deadline_steps,
            fulfillment_cost=fulfillment_cost,
            priority_boost=priority_boost
        )

        # Initialize advanced tracking
        state.lifecycle_stage = ObligationLifecycle.CREATED
        state.assignment_history = []
        state.fulfillment_attempts_history = []
        state.spillover_history = []
        state.tension_history = []
        state.completion_trajectory = []

        # Initialize load distribution tracking
        state.effective_load_distribution = {}
        state.role_contribution_history = defaultdict(list)

        logger.info(f"Initialized obligation {name} (ID: {obligation_id}) with load {base_load:.2f}, deadline {deadline_steps}")
        return state

    def update_obligation_dynamics(self, obligation_state: ObligationState,
                                 assigned_roles: Dict[int, RoleState],
                                 current_step: int, dt: float) -> Dict[str, Any]:
        """
        Update obligation state through complex dynamics including progress,
        deadline pressure, and potential failure modes.

        Args:
            obligation_state: Current obligation state
            assigned_roles: Roles assigned to this obligation
            current_step: Current simulation step
            dt: Time step

        Returns:
            Update results and metrics
        """
        self.performance_metrics["obligation_updates"] += 1

        update_results = {
            'progress_made': 0.0,
            'tension_generated': 0.0,
            'deadline_pressure': 0.0,
            'spillover_risk': 0.0,
            'lifecycle_changes': [],
            'role_contributions': {}
        }

        # Update lifecycle stage
        old_stage = obligation_state.lifecycle_stage
        obligation_state.lifecycle_stage = self._determine_lifecycle_stage(obligation_state, current_step)

        if old_stage != obligation_state.lifecycle_stage:
            update_results['lifecycle_changes'].append({
                'from': old_stage.value,
                'to': obligation_state.lifecycle_stage.value,
                'step': current_step
            })

        # Calculate role contributions
        total_progress = 0.0
        role_contributions = {}

        for role_id, role_state in assigned_roles.items():
            contribution = self._calculate_role_contribution(obligation_state, role_state, dt)
            role_contributions[role_id] = contribution
            total_progress += contribution

            # Track contribution history
            obligation_state.role_contribution_history[role_id].append((current_step, contribution))

        update_results['role_contributions'] = role_contributions
        update_results['progress_made'] = total_progress

        # Update completion status
        old_completion = obligation_state.completion_status
        obligation_state.completion_status = min(1.0, obligation_state.completion_status + total_progress)
        obligation_state.completion_trajectory.append((current_step, obligation_state.completion_status))

        # Calculate deadline pressure
        deadline_pressure = self._calculate_deadline_pressure(obligation_state, current_step)
        update_results['deadline_pressure'] = deadline_pressure

        # Update escalation factor based on pressure
        obligation_state.escalation_factor = 1.0 + deadline_pressure * 0.5

        # Calculate tension impact
        tension_impact = self._calculate_tension_impact(obligation_state, deadline_pressure, dt)
        update_results['tension_generated'] = tension_impact
        obligation_state.tension_generated = tension_impact
        obligation_state.tension_history.append((current_step, tension_impact))

        # Assess spillover risk
        spillover_risk = self._assess_spillover_risk(obligation_state, assigned_roles)
        update_results['spillover_risk'] = spillover_risk
        obligation_state.spillover_risk = spillover_risk

        # Update fulfillment attempts if nearing completion
        if obligation_state.completion_status >= 0.9 and old_completion < 0.9:
            success = self._attempt_fulfillment(obligation_state)
            if success:
                obligation_state.lifecycle_stage = ObligationLifecycle.COMPLETED
            else:
                obligation_state.lifecycle_stage = ObligationLifecycle.FAILED

        return update_results

    def _determine_lifecycle_stage(self, obligation_state: ObligationState, current_step: int) -> ObligationLifecycle:
        """Determine the current lifecycle stage of an obligation."""
        if obligation_state.lifecycle_stage == ObligationLifecycle.COMPLETED:
            return ObligationLifecycle.COMPLETED
        elif obligation_state.lifecycle_stage == ObligationLifecycle.FAILED:
            return ObligationLifecycle.FAILED

        # Check for abandonment
        if (obligation_state.failure_count >= 3 and
            obligation_state.lifecycle_stage != ObligationLifecycle.ABANDONED):
            return ObligationLifecycle.ABANDONED

        # Check completion
        if obligation_state.completion_status >= 1.0:
            return ObligationLifecycle.COMPLETED

        # Check assignment
        if obligation_state.assigned_roles and obligation_state.lifecycle_stage == ObligationLifecycle.CREATED:
            return ObligationLifecycle.ASSIGNED

        # Check active status
        if obligation_state.completion_status > 0.1:
            # Check for pressurization
            deadline_pressure = self._calculate_deadline_pressure(obligation_state, current_step)
            if deadline_pressure > 0.7:
                return ObligationLifecycle.PRESSURIZED
            elif obligation_state.completion_status > 0.5:
                return ObligationLifecycle.FULFILLING
            else:
                return ObligationLifecycle.ACTIVE

        return obligation_state.lifecycle_stage

    def _calculate_role_contribution(self, obligation_state: ObligationState,
                                   role_state: RoleState, dt: float) -> float:
        """Calculate contribution from a specific role to obligation progress."""
        # Base contribution from role activation and load allocation
        activation_factor = role_state.activation_level
        load_allocation = obligation_state.load_distribution.get(role_state.role_id, 0.0)

        # Role efficiency based on stability and capacity
        role_efficiency = role_state.stability_index * (role_state.max_load - role_state.current_load) / role_state.max_load
        role_efficiency = max(0.1, role_efficiency)

        # Obligation-specific factors
        completion_factor = 1.0 - obligation_state.completion_status  # Harder to complete when nearly done
        cost_factor = 1.0 / (1.0 + obligation_state.fulfillment_cost)  # Higher cost = lower contribution

        # Calculate contribution
        base_contribution = activation_factor * load_allocation * role_efficiency * cost_factor * completion_factor

        # Add stochastic variation for realism
        variation = np.random.normal(1.0, 0.1)
        contribution = base_contribution * variation * dt

        return max(0.0, contribution)

    def _calculate_deadline_pressure(self, obligation_state: ObligationState, current_step: int) -> float:
        """Calculate deadline pressure for an obligation."""
        self.performance_metrics["deadline_calculations"] += 1

        if obligation_state.deadline_steps is None:
            return 0.0

        if obligation_state.time_remaining is None:
            obligation_state.time_remaining = obligation_state.deadline_steps

        # Update time remaining
        obligation_state.time_remaining = max(0, obligation_state.time_remaining - 1)

        if obligation_state.time_remaining == 0:
            return 1.0  # Maximum pressure when deadline reached

        # Pressure increases exponentially as deadline approaches
        time_ratio = obligation_state.time_remaining / obligation_state.deadline_steps
        pressure = 1.0 - time_ratio

        # Apply non-linear scaling - pressure increases dramatically in final 20%
        if time_ratio < 0.2:
            pressure = pressure ** 0.5  # Square root for steeper increase

        # Completion-adjusted pressure - more pressure if behind schedule
        expected_completion = 1.0 - time_ratio
        completion_deficit = expected_completion - obligation_state.completion_status
        pressure += completion_deficit * 0.5

        return min(1.0, max(0.0, pressure))

    def _calculate_tension_impact(self, obligation_state: ObligationState,
                                deadline_pressure: float, dt: float) -> float:
        """Calculate tension impact generated by this obligation."""
        self.performance_metrics["tension_calculations"] += 1

        # Base tension from load and completion status
        load_tension = obligation_state.current_load * 0.1
        completion_tension = (1.0 - obligation_state.completion_status) * obligation_state.current_load * 0.05

        # Deadline tension
        deadline_tension = deadline_pressure * obligation_state.current_load * 0.3

        # Failure history tension
        failure_tension = obligation_state.failure_count * obligation_state.current_load * 0.2

        # Escalation factor increases tension
        total_tension = (load_tension + completion_tension + deadline_tension + failure_tension) * obligation_state.escalation_factor

        # Apply time-based decay for immediate tension spikes
        tension_spike = total_tension * dt

        return tension_spike

    def _assess_spillover_risk(self, obligation_state: ObligationState,
                             assigned_roles: Dict[int, RoleState]) -> float:
        """Assess the risk of obligation spillover to other roles."""
        if not assigned_roles:
            return 0.0

        # Base spillover from overload
        load_pressure = obligation_state.current_load / len(assigned_roles)
        overload_risk = min(1.0, load_pressure / 2.0)

        # Role stability factor
        avg_stability = sum(role.stability_index for role in assigned_roles.values()) / len(assigned_roles)
        stability_risk = 1.0 - avg_stability

        # Deadline pressure contribution
        deadline_risk = obligation_state.escalation_factor - 1.0  # Remove base 1.0

        # Failure history risk
        failure_risk = min(1.0, obligation_state.failure_count * 0.2)

        # Completion difficulty
        completion_risk = 1.0 - obligation_state.completion_status

        spillover_risk = (overload_risk * 0.3 + stability_risk * 0.2 + deadline_risk * 0.2 +
                         failure_risk * 0.15 + completion_risk * 0.15)

        return min(1.0, spillover_risk)

    def _attempt_fulfillment(self, obligation_state: ObligationState) -> bool:
        """Attempt to fulfill an obligation."""
        self.performance_metrics["fulfillment_attempts"] += 1

        obligation_state.fulfillment_attempts += 1

        # Calculate fulfillment probability
        base_probability = obligation_state.completion_status

        # Completion bonus
        if obligation_state.completion_status >= 0.95:
            base_probability += 0.1

        # Failure penalty
        failure_penalty = obligation_state.failure_count * 0.1
        base_probability -= failure_penalty

        # Time factor
        time_factor = 1.0
        if obligation_state.time_remaining is not None and obligation_state.deadline_steps is not None:
            time_factor = min(1.0, obligation_state.time_remaining / obligation_state.deadline_steps + 0.5)

        fulfillment_probability = base_probability * time_factor

        # Record attempt
        attempt_record = {
            'step': len(obligation_state.fulfillment_attempts_history),
            'completion_status': obligation_state.completion_status,
            'probability': fulfillment_probability,
            'timestamp': datetime.utcnow()
        }
        obligation_state.fulfillment_attempts_history.append(attempt_record)

        success = np.random.random() < fulfillment_probability

        if success:
            obligation_state.successful_fulfillments += 1
            obligation_state.lifecycle_stage = ObligationLifecycle.COMPLETED
        else:
            obligation_state.failure_count += 1
            # Check for spillover
            if obligation_state.spillover_risk > 0.5:
                obligation_state.lifecycle_stage = ObligationLifecycle.SPILLED_OVER
                self.performance_metrics["spillover_events"] += 1

        return success

    def distribute_obligation_load(self, obligation_state: ObligationState,
                                 available_roles: Dict[int, RoleState],
                                 load_distribution_strategy: str = "balanced") -> Dict[int, float]:
        """
        Distribute obligation load across available roles using various strategies.

        Args:
            obligation_state: Obligation to distribute
            available_roles: Available roles for assignment
            load_distribution_strategy: Distribution strategy

        Returns:
            Load distribution per role
        """
        self.performance_metrics["load_distributions"] += 1

        if not available_roles:
            return {}

        distribution = {}

        if load_distribution_strategy == "balanced":
            distribution = self._distribute_balanced(obligation_state, available_roles)
        elif load_distribution_strategy == "capacity_based":
            distribution = self._distribute_capacity_based(obligation_state, available_roles)
        elif load_distribution_strategy == "priority_based":
            distribution = self._distribute_priority_based(obligation_state, available_roles)
        elif load_distribution_strategy == "efficiency_based":
            distribution = self._distribute_efficiency_based(obligation_state, available_roles)
        else:
            distribution = self._distribute_balanced(obligation_state, available_roles)

        # Update obligation state
        obligation_state.load_distribution = distribution
        obligation_state.assigned_roles = set(distribution.keys())

        # Record assignment
        assignment_record = {
            'strategy': load_distribution_strategy,
            'distribution': distribution.copy(),
            'timestamp': datetime.utcnow()
        }
        obligation_state.assignment_history.append(assignment_record)

        return distribution

    def _distribute_balanced(self, obligation_state: ObligationState,
                           available_roles: Dict[int, RoleState]) -> Dict[int, float]:
        """Balanced load distribution across all available roles."""
        num_roles = len(available_roles)
        if num_roles == 0:
            return {}

        base_load = obligation_state.current_load / num_roles
        return {role_id: base_load for role_id in available_roles.keys()}

    def _distribute_capacity_based(self, obligation_state: ObligationState,
                                 available_roles: Dict[int, RoleState]) -> Dict[int, float]:
        """Distribute load based on role capacity."""
        total_capacity = sum(role.max_load - role.current_load for role in available_roles.values())
        if total_capacity <= 0:
            return self._distribute_balanced(obligation_state, available_roles)

        distribution = {}
        remaining_load = obligation_state.current_load

        for role_id, role_state in available_roles.items():
            available_capacity = role_state.max_load - role_state.current_load
            if available_capacity > 0:
                load_fraction = available_capacity / total_capacity
                allocated_load = min(remaining_load * load_fraction, available_capacity)
                distribution[role_id] = allocated_load
                remaining_load -= allocated_load

        return distribution

    def _distribute_priority_based(self, obligation_state: ObligationState,
                                 available_roles: Dict[int, RoleState]) -> Dict[int, float]:
        """Distribute load based on role priorities."""
        priorities = {rid: role.calculate_effective_priority() for rid, role in available_roles.items()}
        total_priority = sum(priorities.values())

        if total_priority == 0:
            return self._distribute_balanced(obligation_state, available_roles)

        distribution = {}
        for role_id, priority in priorities.items():
            load_fraction = priority / total_priority
            distribution[role_id] = obligation_state.current_load * load_fraction

        return distribution

    def _distribute_efficiency_based(self, obligation_state: ObligationState,
                                   available_roles: Dict[int, RoleState]) -> Dict[int, float]:
        """Distribute load based on role efficiency."""
        efficiencies = {}
        for role_id, role_state in available_roles.items():
            # Efficiency = stability * (1 - current_load_ratio) * priority
            load_ratio = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 1.0
            efficiency = role_state.stability_index * (1.0 - load_ratio) * role_state.calculate_effective_priority()
            efficiencies[role_id] = max(0.1, efficiency)

        total_efficiency = sum(efficiencies.values())

        distribution = {}
        for role_id, efficiency in efficiencies.items():
            load_fraction = efficiency / total_efficiency
            distribution[role_id] = obligation_state.current_load * load_fraction

        return distribution

    def manage_obligation_spillover(self, obligation_state: ObligationState,
                                  source_role: RoleState, target_roles: Dict[int, RoleState],
                                  spillover_intensity: float) -> Dict[str, Any]:
        """
        Manage spillover of obligation load to other roles.

        Args:
            obligation_state: Obligation experiencing spillover
            source_role: Role experiencing overload
            target_roles: Potential target roles for spillover
            spillover_intensity: Intensity of spillover (0.0-1.0)

        Returns:
            Spillover results
        """
        spillover_results = {
            'spillover_occurred': False,
            'load_transferred': 0.0,
            'target_roles': [],
            'tension_generated': 0.0,
            'conflicts_created': []
        }

        if spillover_intensity < 0.3 or not target_roles:
            return spillover_results

        # Calculate spillover load
        source_load = obligation_state.load_distribution.get(source_role.role_id, 0.0)
        spillover_load = source_load * spillover_intensity * 0.5  # Transfer up to 50% of load

        # Find suitable target roles
        suitable_targets = {}
        for role_id, role_state in target_roles.items():
            if role_id == source_role.role_id:
                continue

            # Target suitability based on available capacity and stability
            available_capacity = role_state.max_load - role_state.current_load
            capacity_factor = min(1.0, available_capacity / spillover_load) if spillover_load > 0 else 0

            suitability = capacity_factor * role_state.stability_index
            if suitability > 0.3:  # Minimum suitability threshold
                suitable_targets[role_id] = suitability

        if not suitable_targets:
            return spillover_results

        # Distribute spillover load to targets
        total_suitability = sum(suitable_targets.values())
        transferred_load = 0.0

        for role_id, suitability in suitable_targets.items():
            load_fraction = suitability / total_suitability
            target_load = spillover_load * load_fraction

            # Update obligation distribution
            obligation_state.load_distribution[role_id] = obligation_state.load_distribution.get(role_id, 0.0) + target_load
            obligation_state.assigned_roles.add(role_id)

            transferred_load += target_load
            spillover_results['target_roles'].append(role_id)

            # Update target role
            target_roles[role_id].add_load(obligation_state.obligation_id, target_load)

        if transferred_load > 0:
            # Reduce source role load
            obligation_state.load_distribution[source_role.role_id] -= transferred_load
            source_role.remove_load(obligation_state.obligation_id)

            spillover_results['spillover_occurred'] = True
            spillover_results['load_transferred'] = transferred_load

            # Record spillover event
            spillover_record = {
                'source_role': source_role.role_id,
                'target_roles': spillover_results['target_roles'],
                'load_transferred': transferred_load,
                'intensity': spillover_intensity,
                'timestamp': datetime.utcnow()
            }
            obligation_state.spillover_history.append(spillover_record)

            # Generate tension from spillover
            spillover_results['tension_generated'] = spillover_load * spillover_intensity * 0.2

        return spillover_results

    def generate_obligation_conflicts(self, obligation_state: ObligationState,
                                    role_states: Dict[int, RoleState]) -> List[ConflictState]:
        """
        Generate conflicts arising from obligation assignment and load distribution.

        Args:
            obligation_state: Obligation state
            role_states: States of assigned roles

        Returns:
            List of generated conflicts
        """
        self.performance_metrics["conflict_generations"] += 1

        conflicts = []

        if len(obligation_state.assigned_roles) < 2:
            return conflicts

        assigned_role_states = {rid: role_states[rid] for rid in obligation_state.assigned_roles if rid in role_states}

        # Check for overload conflicts
        for role_id, load in obligation_state.load_distribution.items():
            if role_id not in assigned_role_states:
                continue

            role_state = assigned_role_states[role_id]
            overload_ratio = (role_state.current_load + load) / role_state.max_load

            if overload_ratio > 1.2:  # Significant overload
                conflict = ConflictState(
                    conflict_id=f"obligation_overload_{obligation_state.obligation_id}_{role_id}",
                    conflict_type=ConflictType.CAPACITY_OVERLOAD,
                    actor_id=0,  # Set by caller
                    primary_entity_id=obligation_state.obligation_id,
                    secondary_entity_id=role_id,
                    intensity=min(1.0, (overload_ratio - 1.0) * 0.8),
                    resolution_probability=0.4,
                    escalation_rate=0.1
                )
                conflicts.append(conflict)

        # Check for deadline pressure conflicts between roles
        if obligation_state.time_remaining is not None and obligation_state.time_remaining < 10:
            for i, role1_id in enumerate(obligation_state.assigned_roles):
                for role2_id in list(obligation_state.assigned_roles)[i+1:]:
                    if role1_id not in assigned_role_states or role2_id not in assigned_role_states:
                        continue

                    role1_load = obligation_state.load_distribution.get(role1_id, 0.0)
                    role2_load = obligation_state.load_distribution.get(role2_id, 0.0)

                    # Conflict if loads are significantly unbalanced under deadline pressure
                    load_ratio = max(role1_load, role2_load) / (min(role1_load, role2_load) + 0.1)
                    if load_ratio > 3.0:
                        conflict = ConflictState(
                            conflict_id=f"obligation_deadline_{obligation_state.obligation_id}_{role1_id}_{role2_id}",
                            conflict_type=ConflictType.DEADLINE_PRESSURE,
                            actor_id=0,
                            primary_entity_id=obligation_state.obligation_id,
                            secondary_entity_id=min(role1_id, role2_id),
                            intensity=min(1.0, (load_ratio - 1.0) * 0.1),
                            resolution_probability=0.6,
                            escalation_rate=0.05
                        )
                        conflicts.append(conflict)

        return conflicts

    def optimize_obligation_assignments(self, obligation_states: Dict[int, ObligationState],
                                      role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """
        Optimize obligation-to-role assignments for minimal conflict and maximal efficiency.

        Args:
            obligation_states: All obligation states
            role_states: All role states

        Returns:
            Optimization recommendations
        """
        optimization_results = {
            'reassignments': {},
            'load_redistributions': {},
            'expected_improvements': {
                'conflict_reduction': 0.0,
                'efficiency_gain': 0.0,
                'tension_reduction': 0.0
            },
            'problem_obligations': []
        }

        # Identify problematic obligations
        for obl_id, obl_state in obligation_states.items():
            if obl_state.spillover_risk > 0.6 or obl_state.failure_count >= 2:
                optimization_results['problem_obligations'].append(obl_id)

        # Simple optimization: rebalance loads for problem obligations
        for obl_id in optimization_results['problem_obligations']:
            obl_state = obligation_states[obl_id]
            current_distribution = obl_state.load_distribution

            # Calculate optimal redistribution
            available_roles = {rid: role_states[rid] for rid in obl_state.assigned_roles if rid in role_states}
            optimal_distribution = self._distribute_efficiency_based(obl_state, available_roles)

            if optimal_distribution != current_distribution:
                optimization_results['load_redistributions'][obl_id] = {
                    'current': current_distribution,
                    'optimal': optimal_distribution
                }

        return optimization_results

    def predict_obligation_outcomes(self, obligation_state: ObligationState,
                                  assigned_roles: Dict[int, RoleState],
                                  steps_ahead: int = 10) -> Dict[str, Any]:
        """
        Predict likely outcomes for an obligation over the next N steps.

        Args:
            obligation_state: Obligation to predict
            assigned_roles: Currently assigned roles
            steps_ahead: Number of steps to predict

        Returns:
            Prediction results
        """
        prediction_results = {
            'completion_probability': 0.0,
            'failure_probability': 0.0,
            'spillover_probability': 0.0,
            'expected_completion_time': None,
            'tension_trajectory': [],
            'confidence_level': 0.0
        }

        if not assigned_roles:
            prediction_results['failure_probability'] = 1.0
            return prediction_results

        # Simulate forward progress
        sim_completion = obligation_state.completion_status
        sim_time_remaining = obligation_state.time_remaining
        total_contribution_rate = 0.0

        for role_state in assigned_roles.values():
            contribution_rate = self._calculate_role_contribution(obligation_state, role_state, 1.0)
            total_contribution_rate += contribution_rate

        # Predict completion trajectory
        steps_to_completion = float('inf')
        if total_contribution_rate > 0:
            remaining_completion = 1.0 - sim_completion
            steps_to_completion = remaining_completion / total_contribution_rate

        prediction_results['expected_completion_time'] = steps_to_completion if steps_to_completion != float('inf') else None

        # Estimate probabilities
        if sim_time_remaining is not None and steps_to_completion <= sim_time_remaining:
            prediction_results['completion_probability'] = 0.8  # High chance if time allows
        elif sim_time_remaining is not None and steps_to_completion > sim_time_remaining:
            prediction_results['completion_probability'] = 0.2  # Low chance if behind schedule
        else:
            prediction_results['completion_probability'] = 0.6  # Moderate chance

        prediction_results['failure_probability'] = 1.0 - prediction_results['completion_probability']
        prediction_results['spillover_probability'] = obligation_state.spillover_risk

        # Generate tension trajectory
        for step in range(min(steps_ahead, 20)):
            predicted_completion = min(1.0, sim_completion + total_contribution_rate * step)
            predicted_tension = (1.0 - predicted_completion) * obligation_state.current_load * 0.1
            prediction_results['tension_trajectory'].append(predicted_tension)

        prediction_results['confidence_level'] = 0.7  # Base confidence level

        return prediction_results

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def validate_obligation_states(self, obligation_states: Dict[int, ObligationState]) -> List[str]:
        """Validate obligation states for consistency."""
        errors = []

        for obl_id, obl_state in obligation_states.items():
            if obl_state.base_load <= 0:
                errors.append(f"Obligation {obl_id}: Invalid base load {obl_state.base_load}")

            if obl_state.completion_status < 0 or obl_state.completion_status > 1:
                errors.append(f"Obligation {obl_id}: Invalid completion status {obl_state.completion_status}")

            if obl_state.fulfillment_cost < 0:
                errors.append(f"Obligation {obl_id}: Negative fulfillment cost {obl_state.fulfillment_cost}")

            if obl_state.time_remaining is not None and obl_state.time_remaining < 0:
                errors.append(f"Obligation {obl_id}: Negative time remaining {obl_state.time_remaining}")

        return errors
