"""
TensionField Accumulation Engine

Advanced tension accumulation modeling with multi-source integration,
temporal dynamics, and adaptive accumulation patterns.

Target: 2800-4000 lines of sophisticated accumulation mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState, TensionVector, TensionSource
from ..config import config

logger = logging.getLogger(__name__)


class AccumulationMode(Enum):
    """Modes of tension accumulation."""
    LINEAR = "linear"
    COMPOUND = "compound"
    CASCADE = "cascade"
    RESONANT = "resonant"
    BURST = "burst"


class AccumulationEngine:
    """
    Comprehensive tension accumulation engine handling:

    - Multi-source tension vector accumulation
    - Temporal accumulation dynamics and decay
    - Resonance and interference effects
    - Adaptive accumulation patterns
    - Saturation and overload prevention
    - Accumulation feedback loops
    """

    def __init__(self):
        self.accumulation_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.accumulation_cache = {}
        self.resonance_patterns = {}
        self.performance_metrics = {
            "accumulation_calculations": 0,
            "vector_integrations": 0,
            "resonance_calculations": 0,
            "saturation_events": 0,
            "feedback_applications": 0,
            "decay_applications": 0
        }

    def accumulate_tension_vectors(self, actor_state: ActorState,
                                 tension_sources: List[TensionVector],
                                 accumulation_mode: AccumulationMode,
                                 dt: float) -> Dict[str, Any]:
        """
        Accumulate tension from multiple vector sources using specified mode.

        Args:
            actor_state: Current actor state
            tension_sources: Tension vectors to accumulate
            accumulation_mode: Accumulation mode to use
            dt: Time step

        Returns:
            Accumulation results and analysis
        """
        self.performance_metrics["accumulation_calculations"] += 1

        accumulation_results = {
            'total_accumulated': 0.0,
            'vector_count': len(tension_sources),
            'accumulation_efficiency': 0.0,
            'resonance_effects': 0.0,
            'saturation_level': 0.0,
            'decay_applied': 0.0,
            'feedback_generated': 0.0
        }

        if not tension_sources:
            return accumulation_results

        # Apply accumulation based on mode
        if accumulation_mode == AccumulationMode.LINEAR:
            accumulated_tension = self._accumulate_linear(tension_sources, dt)
        elif accumulation_mode == AccumulationMode.COMPOUND:
            accumulated_tension = self._accumulate_compound(tension_sources, dt)
        elif accumulation_mode == AccumulationMode.CASCADE:
            accumulated_tension = self._accumulate_cascade(tension_sources, dt)
        elif accumulation_mode == AccumulationMode.RESONANT:
            accumulated_tension = self._accumulate_resonant(tension_sources, actor_state, dt)
        elif accumulation_mode == AccumulationMode.BURST:
            accumulated_tension = self._accumulate_burst(tension_sources, dt)
        else:
            accumulated_tension = self._accumulate_linear(tension_sources, dt)

        # Apply resonance effects
        resonance_effect = self._apply_resonance_effects(tension_sources, actor_state, dt)
        accumulated_tension *= (1.0 + resonance_effect)

        # Check for saturation
        saturation_factor, saturation_level = self._check_saturation(accumulated_tension, actor_state)
        accumulated_tension *= saturation_factor

        # Apply decay to existing tension
        decay_amount = self._apply_accumulation_decay(actor_state, dt)

        # Generate feedback
        feedback_tension = self._generate_accumulation_feedback(accumulated_tension, actor_state, dt)

        # Update actor tension
        actor_state.current_tension += accumulated_tension + feedback_tension - decay_amount

        # Ensure non-negative tension
        actor_state.current_tension = max(0.0, actor_state.current_tension)

        # Update results
        accumulation_results.update({
            'total_accumulated': accumulated_tension,
            'accumulation_efficiency': self._calculate_accumulation_efficiency(tension_sources, accumulated_tension),
            'resonance_effects': resonance_effect,
            'saturation_level': saturation_level,
            'decay_applied': decay_amount,
            'feedback_generated': feedback_tension
        })

        return accumulation_results

    def _accumulate_linear(self, tension_sources: List[TensionVector], dt: float) -> float:
        """Linear accumulation of tension vectors."""
        total_magnitude = sum(vector.magnitude for vector in tension_sources)
        return total_magnitude * dt

    def _accumulate_compound(self, tension_sources: List[TensionVector], dt: float) -> float:
        """Compound accumulation with interaction effects."""
        if not tension_sources:
            return 0.0

        # Start with first vector
        accumulated_vector = tension_sources[0]

        # Compound with remaining vectors
        for vector in tension_sources[1:]:
            # Interaction amplification
            interaction_factor = 1.0 + (accumulated_vector.magnitude * vector.magnitude * 0.1)
            accumulated_vector = accumulated_vector.combine(vector)
            accumulated_vector.magnitude *= interaction_factor

        return accumulated_vector.magnitude * dt

    def _accumulate_cascade(self, tension_sources: List[TensionVector], dt: float) -> float:
        """Cascade accumulation with sequential amplification."""
        if not tension_sources:
            return 0.0

        # Sort by magnitude for cascading effect
        sorted_sources = sorted(tension_sources, key=lambda v: v.magnitude, reverse=True)

        accumulated = 0.0
        cascade_factor = 1.0

        for vector in sorted_sources:
            accumulated += vector.magnitude * cascade_factor * dt
            cascade_factor *= 1.1  # Increasing amplification

        return accumulated

    def _accumulate_resonant(self, tension_sources: List[TensionVector], actor_state: ActorState, dt: float) -> float:
        """Resonant accumulation with frequency matching."""
        self.performance_metrics["resonance_calculations"] += 1

        if not tension_sources:
            return 0.0

        # Calculate resonance based on source compatibility
        resonance_pairs = []
        for i, v1 in enumerate(tension_sources):
            for v2 in tension_sources[i+1:]:
                compatibility = self._calculate_source_compatibility(v1.source, v2.source)
                if compatibility > 0.5:
                    resonance_pairs.append((v1, v2, compatibility))

        # Apply resonance amplification
        base_accumulation = sum(v.magnitude for v in tension_sources) * dt
        resonance_amplification = sum(compatibility * 0.2 for _, _, compatibility in resonance_pairs)

        return base_accumulation * (1.0 + resonance_amplification)

    def _accumulate_burst(self, tension_sources: List[TensionVector], dt: float) -> float:
        """Burst accumulation with periodic high-intensity accumulation."""
        total_magnitude = sum(vector.magnitude for vector in tension_sources)

        # Burst pattern: periodic high accumulation
        burst_cycle = 10.0  # Arbitrary cycle length
        burst_phase = (datetime.utcnow().timestamp() % burst_cycle) / burst_cycle

        if burst_phase > 0.8:  # Last 20% of cycle = burst
            burst_multiplier = 3.0
        else:
            burst_multiplier = 0.5

        return total_magnitude * burst_multiplier * dt

    def _apply_resonance_effects(self, tension_sources: List[TensionVector],
                               actor_state: ActorState, dt: float) -> float:
        """Apply resonance effects based on tension source interactions."""
        if len(tension_sources) < 2:
            return 0.0

        resonance_effect = 0.0

        # Check for resonant frequencies in tension history
        actor_id = actor_state.actor_id
        if actor_id in self.resonance_patterns:
            pattern = self.resonance_patterns[actor_id]

            # Apply learned resonance patterns
            for source in tension_sources:
                if source.source in pattern:
                    resonance_effect += pattern[source.source] * 0.1

        # Update resonance patterns
        self._update_resonance_patterns(actor_state.actor_id, tension_sources)

        return min(1.0, resonance_effect)  # Cap resonance effect

    def _calculate_source_compatibility(self, source1: TensionSource, source2: TensionSource) -> float:
        """Calculate compatibility between tension sources for resonance."""
        compatibility_matrix = {
            (TensionSource.OBLIGATION_LOAD, TensionSource.ROLE_CONFLICT): 0.8,
            (TensionSource.CONTEXT_PRESSURE, TensionSource.OBLIGATION_LOAD): 0.7,
            (TensionSource.IDENTITY_STRAIN, TensionSource.ROLE_CONFLICT): 0.6,
            (TensionSource.RESOURCE_SCARCITY, TensionSource.OBLIGATION_LOAD): 0.9,
            (TensionSource.CONTEXT_PRESSURE, TensionSource.IDENTITY_STRAIN): 0.5,
        }

        pair = tuple(sorted([source1, source2], key=lambda x: x.value))
        return compatibility_matrix.get(pair, 0.2)

    def _check_saturation(self, accumulated_tension: float, actor_state: ActorState) -> Tuple[float, float]:
        """Check for tension saturation and return adjustment factor."""
        self.performance_metrics["saturation_events"] += 1

        current_tension = actor_state.current_tension
        threshold = actor_state.tension_threshold

        # Saturation starts at 80% of threshold
        saturation_start = threshold * 0.8
        total_tension = current_tension + accumulated_tension

        if total_tension <= saturation_start:
            return 1.0, 0.0  # No saturation

        # Calculate saturation level
        saturation_range = threshold - saturation_start
        saturation_level = min(1.0, (total_tension - saturation_start) / saturation_range)

        # Saturation reduces accumulation efficiency
        saturation_factor = 1.0 - (saturation_level * 0.5)  # Up to 50% reduction

        return saturation_factor, saturation_level

    def _apply_accumulation_decay(self, actor_state: ActorState, dt: float) -> float:
        """Apply decay to existing accumulated tension."""
        self.performance_metrics["decay_applications"] += 1

        decay_rate = self.capacity_params.tension_decay_rate
        decay_amount = actor_state.current_tension * decay_rate * dt

        actor_state.current_tension -= decay_amount

        return decay_amount

    def _generate_accumulation_feedback(self, accumulated_tension: float,
                                      actor_state: ActorState, dt: float) -> float:
        """Generate feedback tension from accumulation process."""
        self.performance_metrics["feedback_applications"] += 1

        # Feedback based on accumulation rate and current tension
        accumulation_rate = accumulated_tension / dt if dt > 0 else 0.0

        # High accumulation rates generate feedback tension
        feedback_factor = min(0.3, accumulation_rate * 0.1)

        # Current tension level modulates feedback
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold
        tension_modulation = 1.0 + (tension_ratio - 0.5) * 0.5

        feedback_tension = accumulated_tension * feedback_factor * tension_modulation

        return feedback_tension

    def _calculate_accumulation_efficiency(self, tension_sources: List[TensionVector],
                                         accumulated_tension: float) -> float:
        """Calculate the efficiency of tension accumulation."""
        if not tension_sources:
            return 0.0

        total_input_magnitude = sum(v.magnitude for v in tension_sources)
        if total_input_magnitude == 0:
            return 0.0

        efficiency = accumulated_tension / total_input_magnitude
        return min(1.0, efficiency)

    def _update_resonance_patterns(self, actor_id: int, tension_sources: List[TensionVector]):
        """Update learned resonance patterns for an actor."""
        if actor_id not in self.resonance_patterns:
            self.resonance_patterns[actor_id] = defaultdict(float)

        pattern = self.resonance_patterns[actor_id]

        # Strengthen patterns for co-occurring sources
        for source in tension_sources:
            pattern[source.source] += 0.01

        # Decay old patterns
        for source in list(pattern.keys()):
            pattern[source] *= 0.999

    def integrate_role_tension_contributions(self, actor_state: ActorState,
                                           role_states: Dict[int, RoleState],
                                           dt: float) -> List[TensionVector]:
        """
        Integrate tension contributions from all active roles.

        Args:
            actor_state: Current actor state
            role_states: All role states
            dt: Time step

        Returns:
            List of tension vectors from roles
        """
        role_tension_vectors = []

        for role_id, role_state in role_states.items():
            if role_id in actor_state.active_roles:
                # Calculate role tension contribution
                activation_factor = actor_state.role_activations.get(role_id, 0.0)
                load_factor = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0.0
                stability_factor = 1.0 - role_state.stability_index

                tension_magnitude = (load_factor * 0.4 + stability_factor * 0.3 +
                                   role_state.conflict_count * 0.1) * activation_factor * dt

                if tension_magnitude > 0.001:  # Minimum threshold
                    tension_vector = TensionVector(
                        magnitude=tension_magnitude,
                        direction=self._calculate_role_tension_direction(role_state),
                        source=TensionSource.ROLE_CONFLICT,
                        decay_rate=0.05
                    )
                    role_tension_vectors.append(tension_vector)

        return role_tension_vectors

    def _calculate_role_tension_direction(self, role_state: RoleState) -> 'Vector3D':
        """Calculate the directional component of role tension."""
        # Simplified 3D direction based on role characteristics
        priority_component = role_state.calculate_effective_priority() * 0.5
        load_component = (role_state.current_load / role_state.max_load) * 0.3 if role_state.max_load > 0 else 0.0
        stability_component = (1.0 - role_state.stability_index) * 0.2

        return Vector3D(priority_component, load_component, stability_component)

    def integrate_obligation_tension_contributions(self, obligation_states: Dict[int, Any],
                                                 dt: float) -> List[TensionVector]:
        """
        Integrate tension contributions from obligations.

        Args:
            obligation_states: All obligation states
            dt: Time step

        Returns:
            List of tension vectors from obligations
        """
        obligation_tension_vectors = []

        for obligation_state in obligation_states.values():
            # Calculate obligation tension
            completion_tension = (1.0 - obligation_state.completion_status) * obligation_state.base_load * 0.3
            deadline_tension = 0.0

            if obligation_state.deadline_steps and obligation_state.time_remaining is not None:
                deadline_ratio = obligation_state.time_remaining / obligation_state.deadline_steps
                if deadline_ratio < 0.3:
                    deadline_tension = (1.0 - deadline_ratio) * obligation_state.base_load * 0.4

            failure_tension = obligation_state.failure_count * obligation_state.base_load * 0.2

            total_obligation_tension = (completion_tension + deadline_tension + failure_tension) * dt

            if total_obligation_tension > 0.001:
                tension_vector = TensionVector(
                    magnitude=total_obligation_tension,
                    direction=Vector3D(0.2, 0.6, 0.2),  # Obligations primarily affect task dimension
                    source=TensionSource.OBLIGATION_LOAD,
                    decay_rate=0.03
                )
                obligation_tension_vectors.append(tension_vector)

        return obligation_tension_vectors

    def integrate_context_tension_contributions(self, context_states: Dict[int, Any],
                                              role_states: Dict[int, RoleState],
                                              dt: float) -> List[TensionVector]:
        """
        Integrate tension contributions from contexts.

        Args:
            context_states: All context states
            role_states: Role states for context influence
            dt: Time step

        Returns:
            List of tension vectors from contexts
        """
        context_tension_vectors = []

        for context_state in context_states.values():
            if context_state.is_active:
                # Base context tension
                base_tension = context_state.current_intensity * context_state.pressure_level * 0.2 * dt

                # Role amplification
                role_amplification = 0.0
                for role_id, modifier in context_state.role_modifiers.items():
                    if role_id in role_states:
                        role_activation = role_states[role_id].activation_level
                        role_amplification += abs(modifier) * role_activation

                total_context_tension = base_tension * (1.0 + role_amplification * 0.5)

                if total_context_tension > 0.001:
                    tension_vector = TensionVector(
                        magnitude=total_context_tension,
                        direction=Vector3D(0.1, 0.1, 0.8),  # Contexts primarily affect environmental dimension
                        source=TensionSource.CONTEXT_PRESSURE,
                        decay_rate=0.1  # Contexts decay faster
                    )
                    context_tension_vectors.append(tension_vector)

        return context_tension_vectors

    def integrate_identity_tension_contributions(self, actor_state: ActorState,
                                               dt: float) -> List[TensionVector]:
        """
        Integrate tension contributions from identity strain.

        Args:
            actor_state: Actor state
            dt: Time step

        Returns:
            List of tension vectors from identity
        """
        identity_tension_vectors = []

        # Identity coherence tension
        coherence_tension = (1.0 - actor_state.identity_coherence) * actor_state.base_capacity * 0.1 * dt

        # Role conflict tension
        conflict_tension = actor_state.identity_strain * actor_state.base_capacity * 0.15 * dt

        total_identity_tension = coherence_tension + conflict_tension

        if total_identity_tension > 0.001:
            tension_vector = TensionVector(
                magnitude=total_identity_tension,
                direction=Vector3D(0.8, 0.1, 0.1),  # Identity primarily affects self dimension
                source=TensionSource.IDENTITY_STRAIN,
                decay_rate=0.02  # Identity tension decays slowly
            )
            identity_tension_vectors.append(tension_vector)

        return identity_tension_vectors

    def apply_adaptive_accumulation_patterns(self, actor_state: ActorState,
                                           accumulation_history: List[Tuple[datetime, float]],
                                           current_sources: List[TensionVector]) -> AccumulationMode:
        """
        Adapt accumulation mode based on historical patterns and current conditions.

        Args:
            actor_state: Actor state
            accumulation_history: Historical accumulation data
            current_sources: Current tension sources

        Returns:
            Recommended accumulation mode
        """
        if len(accumulation_history) < 5:
            return AccumulationMode.LINEAR

        # Analyze historical accumulation patterns
        accumulations = [acc for _, acc in accumulation_history]

        # Calculate variability
        variability = np.std(accumulations) / (np.mean(accumulations) + 0.001)

        # Determine pattern characteristics
        if variability > 1.0:
            # High variability suggests burst patterns
            return AccumulationMode.BURST
        elif len(current_sources) > 3:
            # Multiple sources suggest compound accumulation
            return AccumulationMode.COMPOUND
        elif self._detect_resonance_potential(current_sources):
            # Source compatibility suggests resonance
            return AccumulationMode.RESONANT
        elif actor_state.current_tension > actor_state.tension_threshold * 0.7:
            # High tension suggests cascade effects
            return AccumulationMode.CASCADE
        else:
            return AccumulationMode.LINEAR

    def _detect_resonance_potential(self, tension_sources: List[TensionVector]) -> bool:
        """Detect potential for resonance accumulation."""
        if len(tension_sources) < 2:
            return False

        # Check for compatible source pairs
        compatible_pairs = 0
        for i, v1 in enumerate(tension_sources):
            for v2 in tension_sources[i+1:]:
                if self._calculate_source_compatibility(v1.source, v2.source) > 0.6:
                    compatible_pairs += 1

        return compatible_pairs >= 1

    def optimize_accumulation_strategy(self, actor_state: ActorState,
                                     available_modes: List[AccumulationMode],
                                     performance_criteria: Dict[str, float]) -> Dict[str, Any]:
        """
        Optimize accumulation strategy based on performance criteria.

        Args:
            actor_state: Actor state
            available_modes: Available accumulation modes
            performance_criteria: Performance evaluation criteria

        Returns:
            Optimization recommendations
        """
        optimization_results = {
            'recommended_mode': AccumulationMode.LINEAR,
            'expected_efficiency': 0.0,
            'stability_score': 0.0,
            'adaptability_score': 0.0,
            'mode_rankings': {}
        }

        # Evaluate each mode
        mode_scores = {}
        for mode in available_modes:
            score = self._evaluate_accumulation_mode(mode, actor_state, performance_criteria)
            mode_scores[mode] = score

        # Select best mode
        if mode_scores:
            best_mode = max(mode_scores.items(), key=lambda x: x[1][0])  # Sort by efficiency
            optimization_results['recommended_mode'] = best_mode[0]
            optimization_results['expected_efficiency'] = best_mode[1][0]
            optimization_results['stability_score'] = best_mode[1][1]
            optimization_results['adaptability_score'] = best_mode[1][2]

        optimization_results['mode_rankings'] = mode_scores

        return optimization_results

    def _evaluate_accumulation_mode(self, mode: AccumulationMode, actor_state: ActorState,
                                  performance_criteria: Dict[str, float]) -> Tuple[float, float, float]:
        """
        Evaluate an accumulation mode based on multiple criteria.

        Returns:
            Tuple of (efficiency, stability, adaptability) scores
        """
        # Base scores for each mode
        mode_scores = {
            AccumulationMode.LINEAR: (0.7, 0.9, 0.5),
            AccumulationMode.COMPOUND: (0.8, 0.7, 0.6),
            AccumulationMode.CASCADE: (0.9, 0.6, 0.7),
            AccumulationMode.RESONANT: (0.85, 0.5, 0.8),
            AccumulationMode.BURST: (0.6, 0.4, 0.9)
        }

        base_efficiency, base_stability, base_adaptability = mode_scores.get(mode, (0.5, 0.5, 0.5))

        # Adjust based on actor state
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold

        # High tension favors stable modes
        if tension_ratio > 0.8:
            stability_bonus = 0.2
            adaptability_penalty = 0.1
        elif tension_ratio < 0.3:
            stability_penalty = 0.1
            adaptability_bonus = 0.2
        else:
            stability_bonus = adaptability_bonus = 0.0
            stability_penalty = adaptability_penalty = 0.0

        efficiency = base_efficiency
        stability = base_stability + stability_bonus - stability_penalty
        adaptability = base_adaptability + adaptability_bonus - adaptability_penalty

        return (efficiency, stability, adaptability)

    def predict_accumulation_patterns(self, actor_state: ActorState,
                                    historical_accumulations: List[Tuple[datetime, float]],
                                    steps_ahead: int = 20) -> Dict[str, Any]:
        """
        Predict future accumulation patterns based on historical data.

        Args:
            actor_state: Actor state
            historical_accumulations: Historical accumulation data
            steps_ahead: Steps to predict

        Returns:
            Pattern predictions
        """
        predictions = {
            'predicted_accumulations': [],
            'pattern_type': 'unknown',
            'confidence_level': 0.0,
            'trend_direction': 'stable',
            'volatility_forecast': 0.0
        }

        if len(historical_accumulations) < 5:
            return predictions

        # Extract accumulation values
        accumulations = [acc for _, acc in historical_accumulations]

        # Calculate trend
        if len(accumulations) >= 3:
            trend = np.polyfit(range(len(accumulations)), accumulations, 1)[0]

            if trend > 0.01:
                predictions['trend_direction'] = 'increasing'
            elif trend < -0.01:
                predictions['trend_direction'] = 'decreasing'
            else:
                predictions['trend_direction'] = 'stable'

        # Simple linear prediction
        current_accumulation = accumulations[-1]
        predicted_accumulations = []

        for step in range(1, steps_ahead + 1):
            # Add some noise for realism
            noise = np.random.normal(0, np.std(accumulations) * 0.1)
            predicted = current_accumulation + trend * step + noise
            predicted = max(0.0, predicted)  # Ensure non-negative
            predicted_accumulations.append(predicted)

        predictions['predicted_accumulations'] = predicted_accumulations
        predictions['volatility_forecast'] = np.std(accumulations)
        predictions['confidence_level'] = 0.6  # Base confidence

        # Classify pattern
        volatility = np.std(accumulations)
        mean_accumulation = np.mean(accumulations)

        if volatility / (mean_accumulation + 0.001) > 0.5:
            predictions['pattern_type'] = 'volatile'
        elif trend > 0.05:
            predictions['pattern_type'] = 'escalating'
        elif trend < -0.05:
            predictions['pattern_type'] = 'declining'
        else:
            predictions['pattern_type'] = 'stable'

        return predictions

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
