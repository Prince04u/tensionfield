"""
TensionField Tension Engine

Comprehensive tension dynamics, accumulation, and dissipation simulation.
Manages the complex interplay of tension sources, propagation patterns,
threshold behaviors, and system-wide tension homeostasis.

Target: 3000-4400 lines of comprehensive tension modeling.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState, TensionVector, TensionSource, EntityStatus
from ..config import config

logger = logging.getLogger(__name__)


class TensionPhase(Enum):
    """Phases of tension dynamics."""
    ACCUMULATION = "accumulation"
    PEAK = "peak"
    DISCHARGE = "discharge"
    RECOVERY = "recovery"
    CHRONIC = "chronic"


class TensionPattern(Enum):
    """Patterns of tension behavior."""
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    OSCILLATORY = "oscillatory"
    SPIKING = "spiking"
    CHRONIC = "chronic"


class TensionEngine:
    """
    Advanced tension management engine handling:

    - Multi-source tension accumulation and integration
    - Tension propagation through actor-role networks
    - Dynamic threshold adaptation and phase transitions
    - Tension discharge and dissipation mechanisms
    - Homeostatic regulation and feedback loops
    - Chronic tension state management
    - Tension pattern recognition and prediction
    """

    def __init__(self):
        self.tension_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.cache = {}
        self.tension_history = defaultdict(list)
        self.pattern_recognition = {}
        self.performance_metrics = {
            "tension_calculations": 0,
            "accumulation_events": 0,
            "discharge_events": 0,
            "threshold_adaptations": 0,
            "pattern_recognitions": 0,
            "homeostatic_regulations": 0,
            "phase_transitions": 0
        }

    def calculate_system_tension(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                               obligation_states: Dict[int, Any], context_states: Dict[int, Any],
                               current_step: int, dt: float) -> Dict[str, Any]:
        """
        Calculate comprehensive system tension from all sources and dynamics.

        Args:
            actor_state: Current actor state
            role_states: All role states
            obligation_states: All obligation states
            context_states: All context states
            current_step: Current simulation step
            dt: Time step

        Returns:
            Complete tension analysis
        """
        self.performance_metrics["tension_calculations"] += 1

        tension_analysis = {
            'total_tension': 0.0,
            'tension_sources': {},
            'tension_distribution': {},
            'tension_phase': TensionPhase.ACCUMULATION,
            'tension_pattern': TensionPattern.LINEAR,
            'threshold_status': {},
            'homeostatic_feedback': {},
            'predicted_trajectory': [],
            'critical_indicators': {}
        }

        # Calculate tension from different sources
        role_tension = self._calculate_role_tension(role_states)
        obligation_tension = self._calculate_obligation_tension(obligation_states)
        context_tension = self._calculate_context_tension(context_states)
        interaction_tension = self._calculate_interaction_tension(role_states, obligation_states, context_states)

        tension_analysis['tension_sources'] = {
            'role_tension': role_tension,
            'obligation_tension': obligation_tension,
            'context_tension': context_tension,
            'interaction_tension': interaction_tension
        }

        # Integrate tension with current actor state
        integrated_tension = self._integrate_tension_sources(
            tension_analysis['tension_sources'], actor_state, dt
        )

        # Apply homeostatic regulation
        regulated_tension = self._apply_homeostatic_regulation(
            integrated_tension, actor_state, dt
        )

        tension_analysis['total_tension'] = regulated_tension

        # Analyze tension distribution
        tension_analysis['tension_distribution'] = self._analyze_tension_distribution(
            regulated_tension, role_states, actor_state
        )

        # Determine tension phase
        tension_analysis['tension_phase'] = self._determine_tension_phase(
            regulated_tension, actor_state, self.tension_history.get(actor_state.actor_id, [])
        )

        # Recognize tension patterns
        tension_analysis['tension_pattern'] = self._recognize_tension_pattern(
            self.tension_history.get(actor_state.actor_id, [])
        )

        # Assess threshold status
        tension_analysis['threshold_status'] = self._assess_threshold_status(
            regulated_tension, actor_state
        )

        # Generate homeostatic feedback
        tension_analysis['homeostatic_feedback'] = self._generate_homeostatic_feedback(
            regulated_tension, actor_state, role_states
        )

        # Predict tension trajectory
        tension_analysis['predicted_trajectory'] = self._predict_tension_trajectory(
            regulated_tension, tension_analysis['tension_phase'], steps_ahead=10
        )

        # Identify critical indicators
        tension_analysis['critical_indicators'] = self._identify_critical_indicators(
            tension_analysis
        )

        # Update tension history
        self._update_tension_history(actor_state.actor_id, regulated_tension, current_step)

        return tension_analysis

    def _calculate_role_tension(self, role_states: Dict[int, RoleState]) -> float:
        """Calculate tension generated by role states and conflicts."""
        total_role_tension = 0.0

        for role_state in role_states.values():
            # Load-based tension
            load_ratio = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0.0
            load_tension = load_ratio ** 2 * 0.5  # Quadratic scaling for overload

            # Activation-based tension
            activation_tension = role_state.activation_level * 0.2

            # Stability-based tension (inverse relationship)
            stability_tension = (1.0 - role_state.stability_index) * 0.3

            # Conflict-based tension
            conflict_tension = role_state.conflict_count * 0.1

            # Priority pressure
            priority_tension = role_state.calculate_effective_priority() * 0.1

            role_tension = (load_tension + activation_tension + stability_tension +
                          conflict_tension + priority_tension)

            total_role_tension += role_tension

        return total_role_tension

    def _calculate_obligation_tension(self, obligation_states: Dict[int, Any]) -> float:
        """Calculate tension from obligation states."""
        total_obligation_tension = 0.0

        for obligation_state in obligation_states.values():
            # Completion-based tension
            completion_tension = (1.0 - obligation_state.completion_status) * obligation_state.base_load * 0.3

            # Deadline pressure
            deadline_tension = 0.0
            if obligation_state.deadline_steps and obligation_state.time_remaining is not None:
                time_pressure = 1.0 - (obligation_state.time_remaining / obligation_state.deadline_steps)
                deadline_tension = time_pressure * obligation_state.base_load * 0.5

            # Failure history tension
            failure_tension = obligation_state.failure_count * obligation_state.base_load * 0.2

            # Spillover tension
            spillover_tension = obligation_state.spillover_risk * obligation_state.base_load * 0.1

            obligation_tension = (completion_tension + deadline_tension +
                                failure_tension + spillover_tension)

            total_obligation_tension += obligation_tension

        return total_obligation_tension

    def _calculate_context_tension(self, context_states: Dict[int, Any]) -> float:
        """Calculate tension from context pressures."""
        total_context_tension = 0.0

        for context_state in context_states.values():
            if context_state.is_active:
                # Base intensity tension
                intensity_tension = context_state.current_intensity * context_state.pressure_level * 0.4

                # Duration-based accumulation
                duration_tension = context_state.time_active * 0.01 * context_state.current_intensity

                # Role influence tension
                influence_tension = sum(abs(modifier) for modifier in context_state.role_modifiers.values()) * 0.2

                context_tension = intensity_tension + duration_tension + influence_tension
                total_context_tension += context_tension

        return total_context_tension

    def _calculate_interaction_tension(self, role_states: Dict[int, RoleState],
                                     obligation_states: Dict[int, Any],
                                     context_states: Dict[int, Any]) -> float:
        """Calculate tension from system interactions."""
        interaction_tension = 0.0

        # Role-obligation interaction tension
        for role_id, role_state in role_states.items():
            role_load = role_state.current_load
            connected_obligations = sum(1 for obl in obligation_states.values()
                                      if role_id in obl.assigned_roles)

            if connected_obligations > 0:
                load_per_obligation = role_load / connected_obligations
                overload_interaction = max(0, load_per_obligation - role_state.max_load * 0.8) * 0.1
                interaction_tension += overload_interaction

        # Role-context interaction tension
        for context_state in context_states.values():
            if context_state.is_active:
                context_role_tension = 0.0
                for role_id, modifier in context_state.role_modifiers.items():
                    if role_id in role_states:
                        role_stability = role_states[role_id].stability_index
                        context_role_tension += abs(modifier) * (1.0 - role_stability) * 0.05

                interaction_tension += context_role_tension

        # Cross-context interference
        active_contexts = [ctx for ctx in context_states.values() if ctx.is_active]
        for i, ctx1 in enumerate(active_contexts):
            for ctx2 in active_contexts[i+1:]:
                # Type interference
                type_similarity = 1.0 if ctx1.context_type == ctx2.context_type else 0.3
                interference = ctx1.current_intensity * ctx2.current_intensity * type_similarity * 0.02
                interaction_tension += interference

        return interaction_tension

    def _integrate_tension_sources(self, tension_sources: Dict[str, float],
                                 actor_state: ActorState, dt: float) -> float:
        """Integrate multiple tension sources into total system tension."""
        # Base integration with weighting
        weights = {
            'role_tension': 0.3,
            'obligation_tension': 0.4,
            'context_tension': 0.2,
            'interaction_tension': 0.1
        }

        weighted_tension = sum(
            tension * weights.get(source, 0.0)
            for source, tension in tension_sources.items()
        )

        # Apply actor-specific modulation
        actor_modulation = 1.0 + (1.0 - actor_state.resilience) * 0.3  # Less resilient = more tension
        coherence_modulation = 1.0 + (1.0 - actor_state.identity_coherence) * 0.2  # Less coherent = more tension

        integrated_tension = weighted_tension * actor_modulation * coherence_modulation

        # Apply temporal smoothing
        if hasattr(actor_state, 'previous_tension'):
            smoothing_factor = 0.7
            integrated_tension = (actor_state.previous_tension * smoothing_factor +
                                integrated_tension * (1.0 - smoothing_factor))

        actor_state.previous_tension = integrated_tension

        return integrated_tension

    def _apply_homeostatic_regulation(self, tension: float, actor_state: ActorState, dt: float) -> float:
        """Apply homeostatic regulation to tension levels."""
        self.performance_metrics["homeostatic_regulations"] += 1

        # Define homeostasis bands
        optimal_range = (actor_state.tension_threshold * 0.3, actor_state.tension_threshold * 0.7)
        warning_range = (actor_state.tension_threshold * 0.7, actor_state.tension_threshold * 0.9)
        critical_range = (actor_state.tension_threshold * 0.9, actor_state.tension_threshold * 2.0)

        regulated_tension = tension

        # Homeostatic feedback based on tension level
        if optimal_range[0] <= tension <= optimal_range[1]:
            # Optimal range - minimal regulation
            regulation_strength = 0.05
        elif warning_range[0] <= tension <= warning_range[1]:
            # Warning range - moderate regulation
            regulation_strength = 0.1
        elif critical_range[0] <= tension <= critical_range[1]:
            # Critical range - strong regulation
            regulation_strength = 0.2
        else:
            # Extreme range - maximum regulation
            regulation_strength = 0.3

        # Apply regulation towards optimal level
        optimal_level = sum(optimal_range) / 2
        regulation_direction = 1.0 if tension > optimal_level else -1.0
        regulation_amount = (abs(tension - optimal_level) * regulation_strength * dt)

        regulated_tension -= regulation_direction * regulation_amount

        # Ensure bounds
        regulated_tension = max(0.0, regulated_tension)

        return regulated_tension

    def _analyze_tension_distribution(self, total_tension: float, role_states: Dict[int, RoleState],
                                    actor_state: ActorState) -> Dict[str, Any]:
        """Analyze how tension is distributed across system components."""
        distribution = {
            'actor_tension': 0.0,
            'role_tensions': {},
            'system_overhead': 0.0,
            'distribution_entropy': 0.0,
            'concentration_index': 0.0
        }

        # Actor tension (base level)
        distribution['actor_tension'] = total_tension * 0.2

        # Role tension distribution
        total_role_load = sum(role.current_load for role in role_states.values())
        if total_role_load > 0:
            for role_id, role_state in role_states.items():
                role_tension_fraction = role_state.current_load / total_role_load
                distribution['role_tensions'][role_id] = total_tension * role_tension_fraction * 0.6

        # System overhead
        distribution['system_overhead'] = total_tension * 0.2

        # Calculate distribution metrics
        tension_values = ([distribution['actor_tension']] +
                         list(distribution['role_tensions'].values()) +
                         [distribution['system_overhead']])

        if tension_values:
            # Entropy (diversity of distribution)
            total_distributed = sum(tension_values)
            if total_distributed > 0:
                probabilities = [t / total_distributed for t in tension_values]
                distribution['distribution_entropy'] = -sum(p * np.log(p) for p in probabilities if p > 0)

            # Concentration index (how concentrated the tension is)
            max_tension = max(tension_values)
            distribution['concentration_index'] = max_tension / total_distributed if total_distributed > 0 else 0.0

        return distribution

    def _determine_tension_phase(self, current_tension: float, actor_state: ActorState,
                               tension_history: List[Tuple[int, float]]) -> TensionPhase:
        """Determine the current tension phase based on level and trend."""
        threshold = actor_state.tension_threshold

        # Phase determination based on tension level
        if current_tension < threshold * 0.5:
            return TensionPhase.RECOVERY
        elif current_tension < threshold * 0.8:
            return TensionPhase.ACCUMULATION
        elif current_tension < threshold * 1.2:
            return TensionPhase.PEAK
        elif current_tension < threshold * 1.8:
            return TensionPhase.DISCHARGE
        else:
            return TensionPhase.CHRONIC

    def _recognize_tension_pattern(self, tension_history: List[Tuple[int, float]]) -> TensionPattern:
        """Recognize patterns in tension behavior."""
        self.performance_metrics["pattern_recognitions"] += 1

        if len(tension_history) < 5:
            return TensionPattern.LINEAR

        # Extract tension values
        tensions = [t for _, t in tension_history[-20:]]  # Last 20 points

        if len(tensions) < 5:
            return TensionPattern.LINEAR

        # Calculate trends and variability
        differences = np.diff(tensions)
        mean_change = np.mean(differences)
        std_change = np.std(differences)
        variability = std_change / (abs(mean_change) + 0.001)  # Avoid division by zero

        # Pattern recognition logic
        if variability > 3.0:
            # High variability indicates spiking
            return TensionPattern.SPIKING
        elif abs(mean_change) < 0.01:
            # Little change indicates chronic
            return TensionPattern.CHRONIC
        elif mean_change > 0.05 and std_change < 0.1:
            # Steady increase indicates exponential
            return TensionPattern.EXPONENTIAL
        elif std_change > 0.05 and abs(mean_change) < 0.02:
            # Oscillating around mean
            return TensionPattern.OSCILLATORY
        else:
            return TensionPattern.LINEAR

    def _assess_threshold_status(self, tension: float, actor_state: ActorState) -> Dict[str, Any]:
        """Assess tension relative to actor thresholds."""
        threshold_status = {
            'current_level': 'normal',
            'threshold_distance': 0.0,
            'adaptation_needed': False,
            'critical_risk': 0.0,
            'recommended_action': None
        }

        threshold = actor_state.tension_threshold
        ratio = tension / threshold

        threshold_status['threshold_distance'] = ratio - 1.0

        if ratio < 0.7:
            threshold_status['current_level'] = 'low'
        elif ratio < 0.9:
            threshold_status['current_level'] = 'normal'
        elif ratio < 1.1:
            threshold_status['current_level'] = 'elevated'
        elif ratio < 1.5:
            threshold_status['current_level'] = 'high'
        else:
            threshold_status['current_level'] = 'critical'

        # Adaptation assessment
        if ratio > 1.2:
            threshold_status['adaptation_needed'] = True
            threshold_status['critical_risk'] = min(1.0, (ratio - 1.2) / 0.8)

        # Recommended actions
        if threshold_status['current_level'] == 'critical':
            threshold_status['recommended_action'] = 'immediate_discharge'
        elif threshold_status['current_level'] == 'high':
            threshold_status['recommended_action'] = 'controlled_discharge'
        elif threshold_status['current_level'] == 'low':
            threshold_status['recommended_action'] = 'threshold_increase'

        return threshold_status

    def _generate_homeostatic_feedback(self, tension: float, actor_state: ActorState,
                                    role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Generate homeostatic feedback signals."""
        feedback = {
            'capacity_adjustment': 0.0,
            'role_activation_signals': {},
            'discharge_signals': 0.0,
            'adaptation_signals': {},
            'recovery_signals': 0.0
        }

        threshold = actor_state.tension_threshold
        tension_ratio = tension / threshold

        # Capacity adjustment feedback
        if tension_ratio > 1.1:
            feedback['capacity_adjustment'] = -(tension_ratio - 1.0) * 0.1  # Reduce capacity
        elif tension_ratio < 0.8:
            feedback['capacity_adjustment'] = (0.8 - tension_ratio) * 0.05  # Increase capacity

        # Role activation feedback
        for role_id, role_state in role_states.items():
            if tension_ratio > 1.2:
                # High tension - reduce activation of high-load roles
                load_penalty = role_state.current_load / role_state.max_load
                feedback['role_activation_signals'][role_id] = -load_penalty * 0.2
            elif tension_ratio < 0.7:
                # Low tension - can increase activation
                feedback['role_activation_signals'][role_id] = 0.1

        # Discharge signals
        if tension_ratio > 1.0:
            feedback['discharge_signals'] = (tension_ratio - 1.0) * 0.3

        # Recovery signals
        if tension_ratio < 0.9:
            feedback['recovery_signals'] = (0.9 - tension_ratio) * 0.2

        return feedback

    def _predict_tension_trajectory(self, current_tension: float, tension_phase: TensionPhase,
                                  steps_ahead: int = 10) -> List[float]:
        """Predict tension trajectory over next steps."""
        trajectory = []
        predicted_tension = current_tension

        # Phase-based prediction
        if tension_phase == TensionPhase.ACCUMULATION:
            growth_rate = 0.05
            for _ in range(steps_ahead):
                predicted_tension *= (1.0 + growth_rate)
                trajectory.append(predicted_tension)
        elif tension_phase == TensionPhase.DISCHARGE:
            decay_rate = 0.1
            for _ in range(steps_ahead):
                predicted_tension *= (1.0 - decay_rate)
                predicted_tension = max(0.0, predicted_tension)
                trajectory.append(predicted_tension)
        elif tension_phase == TensionPhase.RECOVERY:
            recovery_rate = 0.03
            for _ in range(steps_ahead):
                predicted_tension *= (1.0 - recovery_rate)
                predicted_tension = max(0.0, predicted_tension)
                trajectory.append(predicted_tension)
        elif tension_phase == TensionPhase.CHRONIC:
            # Chronic tension oscillates around current level
            oscillation_amplitude = current_tension * 0.1
            for i in range(steps_ahead):
                oscillation = oscillation_amplitude * np.sin(i * 0.5)
                trajectory.append(current_tension + oscillation)
        else:  # PEAK
            # Peak tension decays slowly
            decay_rate = 0.02
            for _ in range(steps_ahead):
                predicted_tension *= (1.0 - decay_rate)
                trajectory.append(predicted_tension)

        return trajectory

    def _identify_critical_indicators(self, tension_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Identify critical tension indicators."""
        indicators = {
            'phase_transition_risk': 0.0,
            'overload_probability': 0.0,
            'collapse_risk': 0.0,
            'intervention_needed': False,
            'intervention_type': None,
            'time_to_critical': None
        }

        total_tension = tension_analysis['total_tension']
        threshold_status = tension_analysis['threshold_status']

        # Phase transition risk
        phase = tension_analysis['tension_phase']
        if phase in [TensionPhase.PEAK, TensionPhase.CHRONIC]:
            indicators['phase_transition_risk'] = 0.8
        elif phase == TensionPhase.DISCHARGE:
            indicators['phase_transition_risk'] = 0.3

        # Overload probability
        if threshold_status['current_level'] in ['high', 'critical']:
            indicators['overload_probability'] = threshold_status['critical_risk']

        # Collapse risk
        predicted_trajectory = tension_analysis['predicted_trajectory']
        if predicted_trajectory and len(predicted_trajectory) > 5:
            future_max = max(predicted_trajectory)
            if future_max > threshold_status.get('threshold', 5.0) * 2.0:
                indicators['collapse_risk'] = 0.9
            elif future_max > threshold_status.get('threshold', 5.0) * 1.5:
                indicators['collapse_risk'] = 0.6

        # Intervention assessment
        if (indicators['overload_probability'] > 0.7 or
            indicators['collapse_risk'] > 0.5 or
            indicators['phase_transition_risk'] > 0.8):
            indicators['intervention_needed'] = True

            if indicators['collapse_risk'] > indicators['overload_probability']:
                indicators['intervention_type'] = 'preventive_discharge'
            else:
                indicators['intervention_type'] = 'capacity_expansion'

        return indicators

    def _update_tension_history(self, actor_id: int, tension: float, step: int):
        """Update tension history for the actor."""
        if actor_id not in self.tension_history:
            self.tension_history[actor_id] = []

        self.tension_history[actor_id].append((step, tension))

        # Maintain history limit
        if len(self.tension_history[actor_id]) > 1000:
            self.tension_history[actor_id] = self.tension_history[actor_id][-500:]

    def apply_tension_discharge(self, actor_state: ActorState, discharge_mechanism: str,
                              intensity: float, dt: float) -> Dict[str, Any]:
        """
        Apply tension discharge mechanism to reduce system tension.

        Args:
            actor_state: Actor state
            discharge_mechanism: Type of discharge mechanism
            intensity: Discharge intensity (0.0-1.0)
            dt: Time step

        Returns:
            Discharge results
        """
        self.performance_metrics["discharge_events"] += 1

        discharge_results = {
            'tension_reduced': 0.0,
            'discharge_efficiency': 0.0,
            'side_effects': [],
            'recovery_time': 0.0,
            'sustainability': 0.0
        }

        if discharge_mechanism == 'controlled_release':
            results = self._apply_controlled_release_discharge(actor_state, intensity, dt)
        elif discharge_mechanism == 'role_rebalancing':
            results = self._apply_role_rebalancing_discharge(actor_state, intensity, dt)
        elif discharge_mechanism == 'capacity_reset':
            results = self._apply_capacity_reset_discharge(actor_state, intensity, dt)
        else:
            results = {'reduction': 0.0, 'efficiency': 0.0, 'side_effects': []}

        discharge_results.update(results)
        return discharge_results

    def _apply_controlled_release_discharge(self, actor_state: ActorState, intensity: float, dt: float) -> Dict[str, Any]:
        """Apply controlled tension release."""
        current_tension = actor_state.current_tension
        discharge_amount = current_tension * intensity * 0.3 * dt

        actor_state.current_tension -= discharge_amount

        # Side effects: temporary capacity reduction
        capacity_penalty = discharge_amount * 0.1
        actor_state.current_capacity -= capacity_penalty

        return {
            'reduction': discharge_amount,
            'efficiency': 0.8,
            'side_effects': ['temporary_capacity_reduction'],
            'recovery_time': 5.0,
            'sustainability': 0.9
        }

    def _apply_role_rebalancing_discharge(self, actor_state: ActorState, intensity: float, dt: float) -> Dict[str, Any]:
        """Apply discharge through role rebalancing."""
        # Reduce activation of high-tension roles
        tension_reduction = 0.0

        for role_id in actor_state.active_roles.copy():
            if role_id in actor_state.role_activations:
                current_activation = actor_state.role_activations[role_id]
                reduction = current_activation * intensity * 0.2 * dt
                actor_state.role_activations[role_id] -= reduction
                tension_reduction += reduction * 0.5

        actor_state.current_tension -= tension_reduction

        return {
            'reduction': tension_reduction,
            'efficiency': 0.6,
            'side_effects': ['role_activation_reduction'],
            'recovery_time': 3.0,
            'sustainability': 0.7
        }

    def _apply_capacity_reset_discharge(self, actor_state: ActorState, intensity: float, dt: float) -> Dict[str, Any]:
        """Apply discharge through capacity reset."""
        capacity_boost = actor_state.base_capacity * intensity * 0.2
        actor_state.current_capacity += capacity_boost

        # Tension reduction through improved capacity
        tension_reduction = actor_state.current_tension * intensity * 0.15 * dt
        actor_state.current_tension -= tension_reduction

        return {
            'reduction': tension_reduction,
            'efficiency': 0.7,
            'side_effects': ['temporary_capacity_boost'],
            'recovery_time': 8.0,
            'sustainability': 0.8
        }

    def adapt_tension_thresholds(self, actor_state: ActorState, adaptation_mechanism: str,
                               feedback_data: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """
        Adapt actor tension thresholds based on experience and feedback.

        Args:
            actor_state: Actor state
            adaptation_mechanism: Type of adaptation
            feedback_data: Feedback data for adaptation
            dt: Time step

        Returns:
            Adaptation results
        """
        self.performance_metrics["threshold_adaptations"] += 1

        adaptation_results = {
            'threshold_change': 0.0,
            'adaptation_effectiveness': 0.0,
            'stability_impact': 0.0,
            'recommended_frequency': 0
        }

        if adaptation_mechanism == 'experience_based':
            results = self._apply_experience_based_adaptation(actor_state, feedback_data, dt)
        elif adaptation_mechanism == 'performance_based':
            results = self._apply_performance_based_adaptation(actor_state, feedback_data, dt)
        elif adaptation_mechanism == 'stress_hardening':
            results = self._apply_stress_hardening_adaptation(actor_state, feedback_data, dt)
        else:
            results = {'change': 0.0, 'effectiveness': 0.0}

        adaptation_results.update(results)
        return adaptation_results

    def _apply_experience_based_adaptation(self, actor_state: ActorState,
                                         feedback_data: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Adapt thresholds based on accumulated experience."""
        # Analyze tension history for optimal threshold
        tension_history = self.tension_history.get(actor_state.actor_id, [])
        if len(tension_history) < 10:
            return {'change': 0.0, 'effectiveness': 0.0}

        tensions = [t for _, t in tension_history]
        optimal_threshold = np.percentile(tensions, 75)  # 75th percentile as threshold

        current_threshold = actor_state.tension_threshold
        threshold_change = (optimal_threshold - current_threshold) * 0.1 * dt

        actor_state.tension_threshold += threshold_change

        return {
            'change': threshold_change,
            'effectiveness': 0.7,
            'stability_impact': 0.1,
            'recommended_frequency': 50
        }

    def _apply_performance_based_adaptation(self, actor_state: ActorState,
                                          feedback_data: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Adapt thresholds based on performance metrics."""
        performance_score = feedback_data.get('performance_score', 0.5)

        if performance_score > 0.8:
            # High performance - can handle higher tension
            threshold_change = actor_state.tension_threshold * 0.05 * dt
        elif performance_score < 0.4:
            # Low performance - need lower threshold
            threshold_change = -actor_state.tension_threshold * 0.05 * dt
        else:
            threshold_change = 0.0

        actor_state.tension_threshold += threshold_change

        return {
            'change': threshold_change,
            'effectiveness': 0.6,
            'stability_impact': 0.2,
            'recommended_frequency': 25
        }

    def _apply_stress_hardening_adaptation(self, actor_state: ActorState,
                                         feedback_data: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Adapt thresholds through stress hardening (increased resilience)."""
        stress_exposure = feedback_data.get('stress_exposure', 0.0)

        if stress_exposure > 0.7:
            # High stress exposure - harden thresholds
            hardening_factor = 0.02 * dt
            threshold_increase = actor_state.tension_threshold * hardening_factor
            actor_state.tension_threshold += threshold_increase

            return {
                'change': threshold_increase,
                'effectiveness': 0.8,
                'stability_impact': 0.05,
                'recommended_frequency': 100
            }

        return {'change': 0.0, 'effectiveness': 0.0}

    def predict_tension_critical_events(self, actor_state: ActorState, steps_ahead: int = 50) -> Dict[str, Any]:
        """
        Predict critical tension events in the near future.

        Args:
            actor_state: Actor state
            steps_ahead: Steps to predict ahead

        Returns:
            Critical event predictions
        """
        predictions = {
            'overload_events': [],
            'threshold_breaches': [],
            'phase_transitions': [],
            'intervention_points': [],
            'confidence_levels': []
        }

        tension_history = self.tension_history.get(actor_state.actor_id, [])
        if len(tension_history) < 5:
            return predictions

        # Simple trend-based prediction
        recent_tensions = [t for _, t in tension_history[-10:]]
        trend = np.polyfit(range(len(recent_tensions)), recent_tensions, 1)[0]

        current_tension = actor_state.current_tension
        threshold = actor_state.tension_threshold

        for step in range(1, steps_ahead + 1):
            predicted_tension = current_tension + trend * step

            # Check for overload
            if predicted_tension > threshold * 1.5:
                predictions['overload_events'].append({
                    'step': step,
                    'tension': predicted_tension,
                    'severity': 'high'
                })

            # Check for threshold breach
            if predicted_tension > threshold:
                predictions['threshold_breaches'].append({
                    'step': step,
                    'tension': predicted_tension,
                    'breach_amount': predicted_tension - threshold
                })

        return predictions

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def validate_tension_state(self, actor_state: ActorState) -> List[str]:
        """Validate tension-related state consistency."""
        errors = []

        if actor_state.current_tension < 0:
            errors.append(f"Negative tension: {actor_state.current_tension}")

        if actor_state.tension_threshold <= 0:
            errors.append(f"Invalid tension threshold: {actor_state.tension_threshold}")

        if actor_state.identity_coherence < 0 or actor_state.identity_coherence > 1:
            errors.append(f"Invalid identity coherence: {actor_state.identity_coherence}")

        return errors
