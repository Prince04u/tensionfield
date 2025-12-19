"""
TensionField Context Engine

Advanced context management and pressure dynamics simulation.
Handles context activation, pressure propagation, role influence modulation,
and environmental factor integration within the actor's operational landscape.

Target: Comprehensive context lifecycle and influence modeling.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ContextState, RoleState, ActorState, EntityStatus
from ..config import config

logger = logging.getLogger(__name__)


class ContextType(Enum):
    """Types of contextual situations."""
    ENVIRONMENTAL = "environmental"
    SOCIAL = "social"
    ORGANIZATIONAL = "organizational"
    PERSONAL = "personal"
    TECHNOLOGICAL = "technological"
    ECONOMIC = "economic"


class PressurePropagation(Enum):
    """Methods of pressure propagation."""
    DIRECT = "direct"
    CASCADE = "cascade"
    RIPPLE = "ripple"
    DOMINO = "domino"


class ContextEngine:
    """
    Comprehensive context management engine handling:

    - Context lifecycle management (creation, activation, decay)
    - Pressure propagation and modulation
    - Role influence application and modification
    - Inter-context interactions and interference
    - Environmental factor integration
    - Context network dynamics
    """

    def __init__(self):
        self.context_params = config.simulation
        self.cache = {}
        self.active_contexts = set()
        self.context_network = defaultdict(set)  # Context relationships
        self.performance_metrics = {
            "context_updates": 0,
            "pressure_calculations": 0,
            "influence_applications": 0,
            "interactions_processed": 0,
            "network_calculations": 0,
            "activation_events": 0,
            "decay_events": 0
        }

    def initialize_context_state(self, context_id: int, name: str, base_pressure: float,
                               duration_steps: Optional[int], activation_probability: float,
                               decay_rate: float, context_type: ContextType = ContextType.ENVIRONMENTAL) -> ContextState:
        """
        Initialize comprehensive context state with advanced tracking.

        Args:
            context_id: Unique context identifier
            name: Context name
            base_pressure: Base pressure level
            duration_steps: Duration in steps (None for indefinite)
            activation_probability: Probability of activation
            decay_rate: Pressure decay rate
            context_type: Type of context

        Returns:
            Fully initialized ContextState
        """
        state = ContextState(
            context_id=context_id,
            name=name,
            base_pressure=base_pressure,
            duration_steps=duration_steps,
            activation_probability=activation_probability,
            decay_rate=decay_rate
        )

        # Initialize advanced tracking structures
        state.context_type = context_type
        state.activation_triggers = []
        state.pressure_history = []
        state.influence_history = []
        state.interaction_history = []
        state.network_connections = set()
        state.pressure_gradient = {}  # Pressure distribution across roles

        logger.info(f"Initialized context {name} (ID: {context_id}) with pressure {base_pressure:.2f}, type {context_type.value}")
        return state

    def update_context_dynamics(self, context_state: ContextState, current_step: int,
                              dt: float, environmental_factors: Dict[str, float] = None) -> Dict[str, Any]:
        """
        Update context through complex dynamics including activation, pressure evolution,
        and environmental interactions.

        Args:
            context_state: Current context state
            current_step: Current simulation step
            dt: Time step
            environmental_factors: External environmental factors

        Returns:
            Update results and metrics
        """
        self.performance_metrics["context_updates"] += 1

        update_results = {
            'pressure_change': 0.0,
            'activation_status_changed': False,
            'interactions_processed': 0,
            'influence_applied': 0.0,
            'network_effects': 0.0,
            'lifecycle_events': []
        }

        old_intensity = context_state.current_intensity
        old_active = context_state.is_active

        # Update intensity based on lifecycle
        context_state.update_intensity(dt)

        # Apply environmental factors
        if environmental_factors:
            environmental_effect = self._apply_environmental_factors(context_state, environmental_factors, dt)
            update_results['network_effects'] += environmental_effect

        # Check for activation triggers
        if not context_state.is_active:
            activation_probability = self._calculate_activation_probability(context_state, current_step)
            if np.random.random() < activation_probability:
                context_state.activate(current_step)
                update_results['activation_status_changed'] = True
                update_results['lifecycle_events'].append('activated')
                self.performance_metrics["activation_events"] += 1

        # Check for deactivation
        elif context_state.duration_steps is not None:
            if context_state.time_active >= context_state.duration_steps:
                context_state.deactivate()
                update_results['activation_status_changed'] = True
                update_results['lifecycle_events'].append('deactivated')
                self.performance_metrics["decay_events"] += 1

        # Update pressure history
        context_state.pressure_history.append((current_step, context_state.current_intensity))

        # Maintain history limits
        if len(context_state.pressure_history) > 100:
            context_state.pressure_history = context_state.pressure_history[-100:]

        update_results['pressure_change'] = context_state.current_intensity - old_intensity

        return update_results

    def _apply_environmental_factors(self, context_state: ContextState,
                                   environmental_factors: Dict[str, float], dt: float) -> float:
        """Apply environmental factors to context intensity."""
        total_effect = 0.0

        for factor_name, factor_value in environmental_factors.items():
            # Different factors affect different context types
            if context_state.context_type == ContextType.ENVIRONMENTAL:
                if factor_name in ['weather', 'location', 'time_of_day']:
                    effect = factor_value * 0.3 * dt
                    context_state.current_intensity += effect
                    total_effect += abs(effect)

            elif context_state.context_type == ContextType.ECONOMIC:
                if factor_name in ['market_volatility', 'economic_indicators']:
                    effect = factor_value * 0.4 * dt
                    context_state.current_intensity += effect
                    total_effect += abs(effect)

            elif context_state.context_type == ContextType.SOCIAL:
                if factor_name in ['social_pressure', 'group_dynamics']:
                    effect = factor_value * 0.25 * dt
                    context_state.current_intensity += effect
                    total_effect += abs(effect)

        # Ensure bounds
        context_state.current_intensity = max(0.0, min(3.0, context_state.current_intensity))

        return total_effect

    def _calculate_activation_probability(self, context_state: ContextState, current_step: int) -> float:
        """Calculate probability of context activation."""
        base_probability = context_state.activation_probability

        # Time-based modulation
        if hasattr(context_state, 'last_activation_step'):
            steps_since_activation = current_step - context_state.last_activation_step
            cooldown_factor = max(0.1, 1.0 - (steps_since_activation * 0.01))
            base_probability *= cooldown_factor

        # Network influence - connected contexts can trigger each other
        network_influence = 0.0
        for connected_context_id in context_state.network_connections:
            # Simplified - in real implementation, check connected context states
            network_influence += 0.1

        base_probability += network_influence

        return min(1.0, base_probability)

    def apply_context_influences(self, context_state: ContextState,
                               role_states: Dict[int, RoleState]) -> Dict[int, float]:
        """
        Apply context influences to roles, modifying their behavior and priorities.

        Args:
            context_state: Active context state
            role_states: Roles to influence

        Returns:
            Influence magnitudes per role
        """
        self.performance_metrics["influence_applications"] += 1

        influences_applied = {}

        if not context_state.is_active:
            return influences_applied

        for role_id, role_state in role_states.items():
            # Calculate context influence on this role
            influence_magnitude = self._calculate_role_influence(context_state, role_state)

            if influence_magnitude > 0.01:  # Minimum influence threshold
                # Apply influence to role
                context_state.apply_influence(role_id, influence_magnitude)
                role_state.apply_context_influence(context_state.context_id, influence_magnitude)

                influences_applied[role_id] = influence_magnitude

                # Update pressure gradient
                context_state.pressure_gradient[role_id] = influence_magnitude

        # Record influence application
        influence_record = {
            'step': len(context_state.influence_history),
            'influences': influences_applied.copy(),
            'total_pressure': context_state.current_intensity,
            'timestamp': datetime.utcnow()
        }
        context_state.influence_history.append(influence_record)

        return influences_applied

    def _calculate_role_influence(self, context_state: ContextState, role_state: RoleState) -> float:
        """Calculate how much a context influences a specific role."""
        # Base influence from context pressure
        base_influence = context_state.current_intensity * 0.2

        # Role-type compatibility
        type_compatibility = self._calculate_type_compatibility(context_state.context_type, role_state)

        # Role state modifiers
        state_modifier = 1.0
        if role_state.activation_level < 0.3:
            state_modifier *= 0.5  # Less influence on inactive roles
        elif role_state.stability_index < 0.5:
            state_modifier *= 1.3  # More influence on unstable roles

        # Existing context modifiers
        existing_modifier = context_state.role_modifiers.get(role_state.role_id, 0.0)
        accumulation_factor = 1.0 + (existing_modifier * 0.5)  # Existing influence amplifies new influence

        influence = base_influence * type_compatibility * state_modifier * accumulation_factor

        # Add stochastic variation
        variation = np.random.normal(1.0, 0.1)
        influence *= variation

        return max(0.0, influence)

    def _calculate_type_compatibility(self, context_type: ContextType, role_state: RoleState) -> float:
        """Calculate compatibility between context type and role."""
        # Simplified compatibility matrix
        compatibility_matrix = {
            ContextType.ENVIRONMENTAL: {
                'field_work': 0.9, 'office_work': 0.6, 'remote_work': 0.4,
                'leadership': 0.7, 'technical': 0.5, 'creative': 0.6
            },
            ContextType.ECONOMIC: {
                'financial': 0.9, 'sales': 0.8, 'management': 0.7,
                'technical': 0.4, 'creative': 0.5, 'field_work': 0.3
            },
            ContextType.SOCIAL: {
                'leadership': 0.8, 'team_coordination': 0.9, 'public_relations': 0.8,
                'technical': 0.4, 'individual_contributor': 0.3
            },
            ContextType.ORGANIZATIONAL: {
                'management': 0.9, 'administration': 0.8, 'leadership': 0.7,
                'technical': 0.5, 'creative': 0.4
            },
            ContextType.PERSONAL: {
                'individual_contributor': 0.7, 'creative': 0.8, 'learning': 0.9,
                'leadership': 0.4, 'team_coordination': 0.3
            },
            ContextType.TECHNOLOGICAL: {
                'technical': 0.9, 'innovation': 0.8, 'research': 0.7,
                'administration': 0.3, 'field_work': 0.2
            }
        }

        # Extract role type from name or use generic compatibility
        role_name_lower = role_state.name.lower()
        role_type_matches = []

        for role_type, compatibility in compatibility_matrix[context_type].items():
            if role_type in role_name_lower:
                role_type_matches.append(compatibility)

        if role_type_matches:
            return max(role_type_matches)
        else:
            return 0.5  # Default compatibility

    def process_context_interactions(self, context_states: Dict[int, ContextState],
                                   propagation_method: PressurePropagation = PressurePropagation.CASCADE) -> Dict[Tuple[int, int], float]:
        """
        Process interactions between active contexts, allowing pressure propagation
        and interference effects.

        Args:
            context_states: All context states
            propagation_method: Method of pressure propagation

        Returns:
            Interaction strengths between context pairs
        """
        self.performance_metrics["interactions_processed"] += 1

        interactions = {}

        active_contexts = {cid: ctx for cid, ctx in context_states.items() if ctx.is_active}

        if len(active_contexts) < 2:
            return interactions

        for i, (ctx1_id, ctx1_state) in enumerate(active_contexts.items()):
            for ctx2_id, ctx2_state in list(active_contexts.items())[i+1:]:
                interaction_strength = self._calculate_context_interaction(ctx1_state, ctx2_state)

                if interaction_strength > 0.1:
                    interactions[(ctx1_id, ctx2_id)] = interaction_strength

                    # Apply interaction effects
                    self._apply_context_interaction(ctx1_state, ctx2_state, interaction_strength, propagation_method)

        return interactions

    def _calculate_context_interaction(self, ctx1: ContextState, ctx2: ContextState) -> float:
        """Calculate interaction strength between two contexts."""
        # Type-based interaction
        type_interaction = self._calculate_type_interaction(ctx1.context_type, ctx2.context_type)

        # Pressure-based interaction
        pressure_diff = abs(ctx1.current_intensity - ctx2.current_intensity)
        pressure_similarity = 1.0 - (pressure_diff / 3.0)  # Normalized to max intensity

        # Network connection bonus
        network_bonus = 1.5 if ctx2.context_id in ctx1.network_connections else 1.0

        interaction = type_interaction * pressure_similarity * network_bonus

        # Distance/time-based decay (simplified)
        temporal_distance = abs(ctx1.activation_step - ctx2.activation_step)
        temporal_decay = max(0.1, 1.0 - (temporal_distance * 0.05))

        interaction *= temporal_decay

        return min(1.0, interaction)

    def _calculate_type_interaction(self, type1: ContextType, type2: ContextType) -> float:
        """Calculate interaction strength between context types."""
        # Interaction matrix
        interaction_matrix = {
            (ContextType.ECONOMIC, ContextType.ORGANIZATIONAL): 0.8,
            (ContextType.SOCIAL, ContextType.ORGANIZATIONAL): 0.7,
            (ContextType.ENVIRONMENTAL, ContextType.TECHNOLOGICAL): 0.6,
            (ContextType.PERSONAL, ContextType.SOCIAL): 0.5,
            (ContextType.ECONOMIC, ContextType.SOCIAL): 0.4,
            (ContextType.TECHNOLOGICAL, ContextType.ECONOMIC): 0.3,
        }

        # Symmetric matrix
        key = tuple(sorted([type1, type2], key=lambda x: x.value))
        return interaction_matrix.get(key, 0.2)  # Default weak interaction

    def _apply_context_interaction(self, ctx1: ContextState, ctx2: ContextState,
                                 interaction_strength: float, propagation_method: PressurePropagation):
        """Apply interaction effects between contexts."""
        if propagation_method == PressurePropagation.DIRECT:
            # Direct pressure transfer
            pressure_transfer = ctx1.current_intensity * interaction_strength * 0.1
            ctx2.current_intensity += pressure_transfer

        elif propagation_method == PressurePropagation.CASCADE:
            # Cascading pressure amplification
            amplification = 1.0 + (interaction_strength * 0.2)
            ctx1.current_intensity *= amplification
            ctx2.current_intensity *= amplification

        elif propagation_method == PressurePropagation.RIPPLE:
            # Ripple effect with decay
            ripple_effect = ctx1.current_intensity * interaction_strength * 0.05
            ctx2.current_intensity += ripple_effect

        # Record interaction
        interaction_record = {
            'partner_context': ctx2.context_id,
            'strength': interaction_strength,
            'method': propagation_method.value,
            'pressure_change': ctx2.current_intensity - ctx2.current_intensity,  # Will be updated
            'timestamp': datetime.utcnow()
        }
        ctx1.interaction_history.append(interaction_record)

    def manage_context_network(self, context_states: Dict[int, ContextState]) -> Dict[str, Any]:
        """
        Manage the network of context relationships and dependencies.

        Args:
            context_states: All context states

        Returns:
            Network analysis results
        """
        self.performance_metrics["network_calculations"] += 1

        network_analysis = {
            'connections': {},
            'clusters': [],
            'centrality': {},
            'pressure_flow': {},
            'network_health': 0.0
        }

        # Build connection graph
        for ctx_id, ctx_state in context_states.items():
            connections = []

            # Find related contexts based on type and historical interactions
            for other_id, other_state in context_states.items():
                if ctx_id == other_id:
                    continue

                # Type similarity
                type_similarity = 1.0 if ctx_state.context_type == other_state.context_type else 0.3

                # Historical interaction strength
                interaction_strength = 0.0
                for interaction in ctx_state.interaction_history:
                    if interaction['partner_context'] == other_id:
                        interaction_strength = max(interaction_strength, interaction['strength'])

                # Network connection threshold
                if type_similarity > 0.5 or interaction_strength > 0.3:
                    connections.append(other_id)
                    ctx_state.network_connections.add(other_id)

            network_analysis['connections'][ctx_id] = connections

        # Calculate network centrality
        for ctx_id in context_states.keys():
            connections = network_analysis['connections'][ctx_id]
            network_analysis['centrality'][ctx_id] = len(connections)

        # Calculate network health
        total_connections = sum(len(conns) for conns in network_analysis['connections'].values())
        max_possible_connections = len(context_states) * (len(context_states) - 1)
        network_analysis['network_health'] = total_connections / max_possible_connections if max_possible_connections > 0 else 0.0

        return network_analysis

    def propagate_pressure_through_network(self, context_states: Dict[int, ContextState],
                                         pressure_source: int, propagation_method: PressurePropagation) -> Dict[int, float]:
        """
        Propagate pressure through the context network from a source context.

        Args:
            context_states: All context states
            pressure_source: Source context ID
            propagation_method: Propagation method

        Returns:
            Pressure changes per context
        """
        pressure_changes = {}

        if pressure_source not in context_states:
            return pressure_changes

        source_context = context_states[pressure_source]
        visited = set([pressure_source])
        propagation_queue = [(pressure_source, source_context.current_intensity, 0)]  # (id, pressure, distance)

        while propagation_queue:
            current_id, current_pressure, distance = propagation_queue.pop(0)
            current_context = context_states[current_id]

            # Apply propagation decay based on method and distance
            decay_factor = self._calculate_propagation_decay(propagation_method, distance)
            propagated_pressure = current_pressure * decay_factor

            if propagated_pressure < 0.01:  # Minimum propagation threshold
                continue

            # Propagate to connected contexts
            for connected_id in current_context.network_connections:
                if connected_id not in visited:
                    connected_context = context_states[connected_id]

                    # Apply propagated pressure
                    old_intensity = connected_context.current_intensity
                    pressure_change = propagated_pressure * 0.3  # Propagation efficiency

                    if propagation_method == PressurePropagation.DOMINO:
                        # Domino effect - full transfer
                        connected_context.current_intensity += pressure_change
                    else:
                        # Gradual pressure increase
                        connected_context.current_intensity += pressure_change * 0.5

                    # Ensure bounds
                    connected_context.current_intensity = max(0.0, min(3.0, connected_context.current_intensity))

                    pressure_changes[connected_id] = connected_context.current_intensity - old_intensity
                    visited.add(connected_id)

                    # Continue propagation if method allows
                    if propagation_method in [PressurePropagation.CASCADE, PressurePropagation.RIPPLE]:
                        propagation_queue.append((connected_id, propagated_pressure, distance + 1))

        return pressure_changes

    def _calculate_propagation_decay(self, method: PressurePropagation, distance: int) -> float:
        """Calculate pressure decay based on propagation method and distance."""
        base_decay = 0.8  # Base decay per step

        if method == PressurePropagation.DIRECT:
            return base_decay if distance == 1 else 0.0
        elif method == PressurePropagation.CASCADE:
            return base_decay ** distance
        elif method == PressurePropagation.RIPPLE:
            return base_decay ** (distance ** 0.5)  # Slower decay for ripples
        elif method == PressurePropagation.DOMINO:
            return 1.0 if distance <= 2 else 0.0  # Domino falls quickly then stops
        else:
            return base_decay ** distance

    def optimize_context_configuration(self, context_states: Dict[int, ContextState],
                                    role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """
        Optimize context configuration for desired pressure patterns and role influences.

        Args:
            context_states: All context states
            role_states: All role states

        Returns:
            Optimization recommendations
        """
        optimization_results = {
            'pressure_adjustments': {},
            'connection_recommendations': [],
            'activation_scheduling': {},
            'expected_effects': {}
        }

        # Analyze current pressure distribution
        current_pressure_distribution = {cid: ctx.current_intensity for cid, ctx in context_states.items()}

        # Find under-utilized contexts
        avg_pressure = sum(current_pressure_distribution.values()) / len(current_pressure_distribution)
        under_utilized = [cid for cid, pressure in current_pressure_distribution.items() if pressure < avg_pressure * 0.5]

        # Recommend pressure increases for under-utilized contexts
        for ctx_id in under_utilized:
            optimization_results['pressure_adjustments'][ctx_id] = avg_pressure * 0.7

        # Recommend network connections
        for ctx_id, ctx_state in context_states.items():
            potential_connections = []
            for other_id, other_state in context_states.items():
                if (ctx_id != other_id and
                    other_id not in ctx_state.network_connections and
                    self._calculate_context_interaction(ctx_state, other_state) > 0.4):
                    potential_connections.append(other_id)

            if potential_connections:
                optimization_results['connection_recommendations'].append({
                    'context_id': ctx_id,
                    'recommended_connections': potential_connections
                })

        return optimization_results

    def predict_context_evolution(self, context_state: ContextState, steps_ahead: int = 10) -> Dict[str, Any]:
        """
        Predict how a context will evolve over the next N steps.

        Args:
            context_state: Context to predict
            steps_ahead: Number of steps to predict

        Returns:
            Prediction results
        """
        prediction_results = {
            'intensity_trajectory': [],
            'activation_probability': 0.0,
            'deactivation_step': None,
            'peak_intensity': 0.0,
            'total_pressure_applied': 0.0,
            'confidence_level': 0.0
        }

        # Simulate intensity evolution
        sim_intensity = context_state.current_intensity
        sim_active = context_state.is_active
        sim_time_active = context_state.time_active

        for step in range(steps_ahead):
            if sim_active:
                # Active decay
                sim_intensity *= (1.0 - context_state.decay_rate)
                sim_time_active += 1

                # Check deactivation
                if (context_state.duration_steps is not None and
                    sim_time_active >= context_state.duration_steps):
                    sim_active = False
                    prediction_results['deactivation_step'] = step
            else:
                # Inactive decay towards zero
                sim_intensity *= (1.0 - context_state.decay_rate * 0.5)

            sim_intensity = max(0.0, sim_intensity)
            prediction_results['intensity_trajectory'].append(sim_intensity)
            prediction_results['peak_intensity'] = max(prediction_results['peak_intensity'], sim_intensity)

        # Calculate activation probability if currently inactive
        if not context_state.is_active:
            prediction_results['activation_probability'] = context_state.activation_probability

        # Estimate total pressure
        prediction_results['total_pressure_applied'] = sum(prediction_results['intensity_trajectory']) * 0.1

        prediction_results['confidence_level'] = 0.75  # Base confidence

        return prediction_results

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def validate_context_states(self, context_states: Dict[int, ContextState]) -> List[str]:
        """Validate context states for consistency."""
        errors = []

        for ctx_id, ctx_state in context_states.items():
            if ctx_state.base_pressure < 0 or ctx_state.base_pressure > 3.0:
                errors.append(f"Context {ctx_id}: Invalid base pressure {ctx_state.base_pressure}")

            if ctx_state.current_intensity < 0 or ctx_state.current_intensity > 3.0:
                errors.append(f"Context {ctx_id}: Invalid current intensity {ctx_state.current_intensity}")

            if ctx_state.decay_rate < 0 or ctx_state.decay_rate > 1.0:
                errors.append(f"Context {ctx_id}: Invalid decay rate {ctx_state.decay_rate}")

        return errors
