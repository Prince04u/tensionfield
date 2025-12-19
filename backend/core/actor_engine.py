"""
TensionField Actor Engine

Comprehensive actor state management and behavior simulation for the Role, Obligation & Expectation Conflict Engine.
Handles actor capacity, resilience, tension accumulation, and identity coherence calculations.
"""

from typing import Dict, List, Optional, Set, Tuple, Any
import numpy as np
import logging
from datetime import datetime

from ..models import ActorState, RoleState, TensionVector, TensionSource, EntityStatus, Vector3D
from ..config import config

logger = logging.getLogger(__name__)


class ActorEngine:
    """
    Engine responsible for actor state management and behavior simulation.

    Handles:
    - Capacity calculations and limits
    - Tension accumulation and decay
    - Identity coherence and strain
    - Role activation and deactivation
    - Resilience and adaptation
    """

    def __init__(self):
        self.capacity_params = config.simulation
        self.engine_params = config.get_engine_params("actor_engine")
        self.cache = {}
        self.performance_metrics = {
            "capacity_calculations": 0,
            "tension_updates": 0,
            "coherence_updates": 0,
            "adaptation_events": 0
        }

    def initialize_actor_state(self, actor_id: int, name: str, base_capacity: float, resilience: float) -> ActorState:
        """
        Initialize a new actor state with given parameters.

        Args:
            actor_id: Unique identifier for the actor
            name: Actor name
            base_capacity: Base capacity value
            resilience: Resilience factor

        Returns:
            Initialized ActorState object
        """
        state = ActorState(
            actor_id=actor_id,
            name=name,
            base_capacity=base_capacity,
            current_capacity=base_capacity,
            resilience=resilience,
            tension_threshold=self.capacity_params.tension_threshold_warning * (2 - resilience)
        )

        # Initialize role coherence matrix
        state.role_coherence_matrix = {}

        logger.info(f"Initialized actor {name} (ID: {actor_id}) with capacity {base_capacity:.2f}, resilience {resilience:.2f}")
        return state

    def update_actor_capacity(self, actor_state: ActorState, dt: float) -> float:
        """
        Update actor's current capacity based on tension, coherence, and time.

        Args:
            actor_state: Current actor state
            dt: Time step

        Returns:
            Updated capacity value
        """
        self.performance_metrics["capacity_calculations"] += 1

        # Base capacity regeneration
        capacity_regen = self.capacity_params.base_actor_capacity * 0.1 * dt
        actor_state.current_capacity += capacity_regen

        # Tension-based capacity reduction
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold
        tension_penalty = actor_state.current_capacity * tension_ratio * 0.3

        # Coherence-based capacity bonus/penalty
        coherence_effect = (actor_state.identity_coherence - 0.5) * actor_state.current_capacity * 0.2

        # Resilience effect (reduces penalty magnitude)
        effective_penalty = tension_penalty * (1.0 - actor_state.resilience * 0.5)

        # Apply capacity changes
        actor_state.current_capacity -= effective_penalty
        actor_state.current_capacity += coherence_effect

        # Apply bounds
        actor_state.current_capacity = max(
            0.1 * actor_state.base_capacity,
            min(actor_state.base_capacity * 1.5, actor_state.current_capacity)
        )

        return actor_state.current_capacity

    def accumulate_tension(self, actor_state: ActorState, tension_sources: List[TensionVector], dt: float) -> float:
        """
        Accumulate tension from multiple sources.

        Args:
            actor_state: Current actor state
            tension_sources: List of tension vectors to accumulate
            dt: Time step

        Returns:
            Updated total tension
        """
        self.performance_metrics["tension_updates"] += 1

        # Add new tension vectors
        for vector in tension_sources:
            actor_state.add_tension_vector(vector)

        # Apply decay to existing tension
        actor_state.apply_tension_decay(dt)

        # Combine tension vectors using vector addition
        self._combine_tension_vectors(actor_state)

        # Check for overload conditions
        if actor_state.current_tension > actor_state.tension_threshold * 1.5:
            self._handle_tension_overload(actor_state, dt)

        return actor_state.current_tension

    def _combine_tension_vectors(self, actor_state: ActorState):
        """Combine tension vectors using vector mathematics."""
        if not actor_state.tension_vectors:
            actor_state.current_tension = 0.0
            return

        # Vector summation
        total_vector = Vector3D(0, 0, 0)
        max_source_magnitude = 0.0

        for vector in actor_state.tension_vectors:
            scaled_direction = vector.direction * vector.magnitude
            total_vector = total_vector + scaled_direction
            max_source_magnitude = max(max_source_magnitude, vector.magnitude)

        # Calculate resultant magnitude with non-linear scaling
        base_magnitude = total_vector.magnitude()
        interaction_factor = min(1.0, len(actor_state.tension_vectors) / 5.0)
        amplification = 1.0 + (interaction_factor * 0.3)

        actor_state.current_tension = base_magnitude * amplification

    def _handle_tension_overload(self, actor_state: ActorState, dt: float):
        """Handle tension overload conditions."""
        overload_ratio = actor_state.current_tension / actor_state.tension_threshold

        # Increased decay rate during overload
        overload_decay = self.capacity_params.tension_decay_rate * overload_ratio
        for vector in actor_state.tension_vectors:
            vector.magnitude *= (1.0 - overload_decay * dt)

        # Potential role shedding
        if overload_ratio > 2.0 and len(actor_state.active_roles) > 1:
            self._shed_overloaded_roles(actor_state)

        logger.warning(f"Actor {actor_state.name} experiencing tension overload: {actor_state.current_tension:.2f}")

    def _shed_overloaded_roles(self, actor_state: ActorState):
        """Automatically shed roles during overload conditions."""
        # Find role with lowest priority and highest load
        role_scores = {}
        for role_id in actor_state.active_roles:
            priority = actor_state.role_priorities.get(role_id, 0.5)
            load_contribution = actor_state.get_role_load_contribution(role_id)
            score = (1.0 - priority) + load_contribution  # Higher score = more likely to shed
            role_scores[role_id] = score

        if role_scores:
            role_to_shed = max(role_scores.items(), key=lambda x: x[1])[0]
            actor_state.deactivate_role(role_to_shed)
            self.performance_metrics["adaptation_events"] += 1

            logger.info(f"Actor {actor_state.name} shed role {role_to_shed} due to overload")

    def update_identity_coherence(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                active_conflicts: Dict[Tuple[int, int], float], dt: float) -> float:
        """
        Update actor's identity coherence based on role conflicts and stability.

        Args:
            actor_state: Current actor state
            role_states: States of all roles
            active_conflicts: Current role conflicts
            dt: Time step

        Returns:
            Updated coherence value
        """
        self.performance_metrics["coherence_updates"] += 1

        if not actor_state.active_roles:
            actor_state.identity_coherence = 1.0
            actor_state.identity_strain = 0.0
            return 1.0

        # Calculate role stability contributions
        stability_sum = 0.0
        stability_count = 0

        for role_id in actor_state.active_roles:
            if role_id in role_states:
                stability_sum += role_states[role_id].stability_index
                stability_count += 1

        base_stability = stability_sum / stability_count if stability_count > 0 else 1.0

        # Calculate conflict-based strain
        conflict_strain = 0.0
        conflict_count = 0

        for (role1, role2), conflict_level in active_conflicts.items():
            if role1 in actor_state.active_roles and role2 in actor_state.active_roles:
                conflict_strain += conflict_level
                conflict_count += 1

        avg_conflict = conflict_strain / conflict_count if conflict_count > 0 else 0.0

        # Update role coherence matrix
        self._update_role_coherence_matrix(actor_state, active_conflicts)

        # Calculate coherence decay/growth
        target_coherence = base_stability * (1.0 - avg_conflict * 0.7)
        coherence_change = (target_coherence - actor_state.identity_coherence) * 0.1 * dt

        actor_state.identity_coherence += coherence_change
        actor_state.identity_coherence = max(0.1, min(1.0, actor_state.identity_coherence))
        actor_state.identity_strain = avg_conflict

        return actor_state.identity_coherence

    def _update_role_coherence_matrix(self, actor_state: ActorState,
                                    active_conflicts: Dict[Tuple[int, int], float]):
        """Update the role coherence matrix based on conflicts."""
        active_role_list = list(actor_state.active_roles)

        # Initialize/update matrix
        for i, role1 in enumerate(active_role_list):
            for role2 in active_role_list[i+1:]:
                pair = (min(role1, role2), max(role1, role2))
                conflict_level = active_conflicts.get(pair, 0.0)

                # Coherence decays with conflict, grows without
                current_coherence = actor_state.role_coherence_matrix.get(pair, 1.0)
                if conflict_level > 0.1:
                    current_coherence *= (1.0 - conflict_level * 0.1)
                else:
                    current_coherence = min(1.0, current_coherence + 0.01)

                current_coherence = max(0.0, current_coherence)
                actor_state.role_coherence_matrix[pair] = current_coherence

    def manage_role_activation(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                             context_pressures: Dict[int, float], dt: float) -> Set[int]:
        """
        Manage role activation levels based on capacity, priority, and context.

        Args:
            actor_state: Current actor state
            role_states: States of all available roles
            context_pressures: Context pressures affecting roles
            dt: Time step

        Returns:
            Set of active role IDs
        """
        available_capacity = actor_state.calculate_effective_capacity()
        total_demand = 0.0

        # Calculate demand for each role
        role_demands = {}
        for role_id, role_state in role_states.items():
            # Base demand from role priority
            base_demand = role_state.base_priority * role_state.cost_factor

            # Context pressure effects
            context_effect = context_pressures.get(role_id, 0.0)
            demand_multiplier = 1.0 + context_effect * 0.5

            role_demands[role_id] = base_demand * demand_multiplier
            total_demand += role_demands[role_id]

        # Capacity allocation
        if total_demand <= available_capacity:
            # All roles can be fully activated
            for role_id in role_states.keys():
                target_activation = 1.0
                actor_state.update_role_activation(role_id, target_activation)
                actor_state.activate_role(role_id, role_states[role_id].base_priority)
        else:
            # Prioritized allocation
            self._allocate_capacity_prioritized(actor_state, role_states, role_demands, available_capacity)

        # Update role states
        for role_id in actor_state.active_roles.copy():
            if role_id in role_states:
                role_state = role_states[role_id]
                role_state.target_activation = actor_state.role_activations.get(role_id, 0.0)
                role_state.update_activation(dt)

                # Deactivate if activation drops too low
                if role_state.activation_level < 0.05:
                    actor_state.deactivate_role(role_id)

        return actor_state.active_roles

    def _allocate_capacity_prioritized(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                     role_demands: Dict[int, float], available_capacity: float):
        """Allocate capacity to roles based on priority."""
        # Sort roles by priority (descending)
        sorted_roles = sorted(
            role_states.items(),
            key=lambda x: x[1].calculate_effective_priority(),
            reverse=True
        )

        remaining_capacity = available_capacity

        for role_id, role_state in sorted_roles:
            demand = role_demands.get(role_id, 0.0)

            if demand <= remaining_capacity:
                # Full activation
                activation = 1.0
                remaining_capacity -= demand
            else:
                # Partial activation
                activation = remaining_capacity / demand if demand > 0 else 0.0
                remaining_capacity = 0

            actor_state.update_role_activation(role_id, activation)
            if activation > 0.1:
                actor_state.activate_role(role_id, role_state.base_priority)
            else:
                actor_state.deactivate_role(role_id)

            if remaining_capacity <= 0:
                break

    def calculate_adaptation_potential(self, actor_state: ActorState) -> float:
        """
        Calculate the actor's potential for adaptation to new roles/challenges.

        Returns:
            Adaptation potential score (0.0 to 1.0)
        """
        # Based on resilience, coherence, and available capacity
        resilience_factor = actor_state.resilience
        coherence_factor = actor_state.identity_coherence
        capacity_factor = actor_state.calculate_effective_capacity() / actor_state.base_capacity

        # Tension reduces adaptation potential
        tension_factor = 1.0 - min(1.0, actor_state.current_tension / actor_state.tension_threshold)

        adaptation = (resilience_factor * 0.3 + coherence_factor * 0.3 +
                     capacity_factor * 0.2 + tension_factor * 0.2)

        return max(0.0, min(1.0, adaptation))

    def simulate_resilience_response(self, actor_state: ActorState, stress_level: float) -> float:
        """
        Simulate the actor's resilience response to stress.

        Args:
            actor_state: Current actor state
            stress_level: Current stress level (0.0 to 1.0)

        Returns:
            Resilience response effectiveness (0.0 to 1.0)
        """
        # Resilience follows a non-linear response curve
        base_response = actor_state.resilience

        # Optimal stress levels enhance resilience response
        optimal_stress = 0.3
        stress_distance = abs(stress_level - optimal_stress)
        stress_modifier = 1.0 - (stress_distance / optimal_stress)

        # Coherence affects resilience effectiveness
        coherence_modifier = actor_state.identity_coherence

        # Fatigue reduces resilience over time
        fatigue_factor = 1.0 - min(0.5, actor_state.current_tension / (actor_state.tension_threshold * 2))

        response = base_response * stress_modifier * coherence_modifier * fatigue_factor
        return max(0.0, min(1.0, response))

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def validate_actor_state(self, actor_state: ActorState) -> List[str]:
        """Validate actor state for consistency."""
        errors = []

        if actor_state.base_capacity <= 0:
            errors.append(f"Invalid base capacity: {actor_state.base_capacity}")

        if not 0 <= actor_state.resilience <= 1:
            errors.append(f"Invalid resilience: {actor_state.resilience}")

        if actor_state.current_tension < 0:
            errors.append(f"Negative tension: {actor_state.current_tension}")

        if not 0 <= actor_state.identity_coherence <= 1:
            errors.append(f"Invalid coherence: {actor_state.identity_coherence}")

        return errors
