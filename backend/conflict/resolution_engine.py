"""
TensionField Conflict Resolution Engine

Advanced conflict resolution strategies and negotiation mechanisms
for resolving role incompatibilities and obligation clashes.

Target: Comprehensive conflict resolution mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ConflictState, RoleState, ActorState
from ..config import config

logger = logging.getLogger(__name__)


class ResolutionStrategy(Enum):
    """Strategies for conflict resolution."""
    NEGOTIATION = "negotiation"
    PRIORITY_ADJUSTMENT = "priority_adjustment"
    LOAD_REDISTRIBUTION = "load_redistribution"
    ROLE_SPECIALIZATION = "role_specialization"
    COMPROMISE = "compromise"
    ESCALATION = "escalation"


class NegotiationOutcome(Enum):
    """Possible outcomes of conflict negotiation."""
    FULL_RESOLUTION = "full_resolution"
    PARTIAL_RESOLUTION = "partial_resolution"
    IMPASSE = "impasse"
    ESCALATION = "escalation"


class ResolutionEngine:
    """
    Comprehensive conflict resolution engine handling:

    - Multi-strategy conflict resolution
    - Negotiation and compromise mechanisms
    - Priority adjustment and load balancing
    - Resolution effectiveness tracking
    - Adaptive strategy selection
    - Resolution pattern learning
    """

    def __init__(self):
        self.resolution_params = config.get_engine_params("conflict_detector")
        self.capacity_params = config.simulation
        self.resolution_history = defaultdict(list)
        self.strategy_effectiveness = defaultdict(lambda: {'attempts': 0, 'successes': 0})
        self.negotiation_patterns = {}
        self.performance_metrics = {
            "resolution_attempts": 0,
            "successful_resolutions": 0,
            "negotiation_rounds": 0,
            "strategy_selections": 0,
            "compromise_calculations": 0,
            "escalation_events": 0
        }

    def attempt_conflict_resolution(self, conflict: ConflictState, role_states: Dict[int, RoleState],
                                  actor_state: ActorState, available_strategies: List[ResolutionStrategy] = None) -> Dict[str, Any]:
        """
        Attempt to resolve a conflict using optimal strategy selection.

        Args:
            conflict: Conflict to resolve
            role_states: Current role states
            actor_state: Actor state
            available_strategies: Available resolution strategies

        Returns:
            Resolution attempt results
        """
        self.performance_metrics["resolution_attempts"] += 1

        resolution_attempt = {
            'conflict_id': conflict.conflict_id,
            'strategy_used': None,
            'outcome': NegotiationOutcome.IMPASSE,
            'resolution_level': 0.0,
            'tension_reduced': 0.0,
            'negotiation_rounds': 0,
            'compromise_reached': False,
            'escalation_risk': 0.0,
            'attempt_timestamp': datetime.utcnow()
        }

        # Select optimal resolution strategy
        if available_strategies is None:
            available_strategies = list(ResolutionStrategy)

        selected_strategy = self._select_resolution_strategy(
            conflict, role_states, actor_state, available_strategies
        )
        resolution_attempt['strategy_used'] = selected_strategy.value

        # Apply selected strategy
        if selected_strategy == ResolutionStrategy.NEGOTIATION:
            result = self._apply_negotiation_strategy(conflict, role_states, actor_state)
        elif selected_strategy == ResolutionStrategy.PRIORITY_ADJUSTMENT:
            result = self._apply_priority_adjustment_strategy(conflict, role_states)
        elif selected_strategy == ResolutionStrategy.LOAD_REDISTRIBUTION:
            result = self._apply_load_redistribution_strategy(conflict, role_states)
        elif selected_strategy == ResolutionStrategy.ROLE_SPECIALIZATION:
            result = self._apply_role_specialization_strategy(conflict, role_states)
        elif selected_strategy == ResolutionStrategy.COMPROMISE:
            result = self._apply_compromise_strategy(conflict, role_states, actor_state)
        else:
            result = {'outcome': NegotiationOutcome.IMPASSE, 'resolution_level': 0.0}

        # Update resolution attempt with results
        resolution_attempt.update(result)

        # Track strategy effectiveness
        self._update_strategy_effectiveness(selected_strategy, result['outcome'])

        # Record resolution attempt
        self._record_resolution_attempt(conflict, resolution_attempt, actor_state.actor_id)

        return resolution_attempt

    def _select_resolution_strategy(self, conflict: ConflictState, role_states: Dict[int, RoleState],
                                  actor_state: ActorState, available_strategies: List[ResolutionStrategy]) -> ResolutionStrategy:
        """Select the optimal resolution strategy for a conflict."""
        self.performance_metrics["strategy_selections"] += 1

        strategy_scores = {}

        for strategy in available_strategies:
            score = self._evaluate_strategy_effectiveness(strategy, conflict, role_states, actor_state)
            strategy_scores[strategy] = score

        # Select strategy with highest score
        if strategy_scores:
            best_strategy = max(strategy_scores.items(), key=lambda x: x[1])[0]
            return best_strategy

        # Fallback to negotiation
        return ResolutionStrategy.NEGOTIATION

    def _evaluate_strategy_effectiveness(self, strategy: ResolutionStrategy, conflict: ConflictState,
                                       role_states: Dict[int, RoleState], actor_state: ActorState) -> float:
        """Evaluate the effectiveness of a resolution strategy for a specific conflict."""

        # Base effectiveness from historical performance
        historical_effectiveness = self.strategy_effectiveness[strategy]['successes'] / max(1, self.strategy_effectiveness[strategy]['attempts'])

        # Strategy-specific scoring
        strategy_score = 0.0

        if strategy == ResolutionStrategy.NEGOTIATION:
            # Effective for medium-intensity conflicts
            strategy_score = 1.0 - abs(conflict.intensity - 0.5) * 0.5
        elif strategy == ResolutionStrategy.PRIORITY_ADJUSTMENT:
            # Effective when priority differences are the main issue
            if conflict.conflict_type.value == 'priority_clash':
                strategy_score = 0.8
            else:
                strategy_score = 0.4
        elif strategy == ResolutionStrategy.LOAD_REDISTRIBUTION:
            # Effective for capacity overload conflicts
            if conflict.conflict_type.value == 'capacity_overload':
                strategy_score = 0.9
            else:
                strategy_score = 0.3
        elif strategy == ResolutionStrategy.ROLE_SPECIALIZATION:
            # Effective for resource contention
            if conflict.conflict_type.value == 'resource_contention':
                strategy_score = 0.7
            else:
                strategy_score = 0.2
        elif strategy == ResolutionStrategy.COMPROMISE:
            # Generally effective but requires actor involvement
            strategy_score = 0.6
        elif strategy == ResolutionStrategy.ESCALATION:
            # Low effectiveness - used as last resort
            strategy_score = 0.1

        # Adjust for conflict intensity (higher intensity = harder to resolve)
        intensity_penalty = conflict.intensity * 0.3

        # Adjust for actor coherence (lower coherence = harder resolution)
        coherence_factor = actor_state.identity_coherence

        final_score = (historical_effectiveness * 0.4 + strategy_score * 0.4 +
                      coherence_factor * 0.2) - intensity_penalty

        return max(0.0, min(1.0, final_score))

    def _apply_negotiation_strategy(self, conflict: ConflictState, role_states: Dict[int, RoleState],
                                  actor_state: ActorState) -> Dict[str, Any]:
        """Apply negotiation-based conflict resolution."""
        self.performance_metrics["negotiation_rounds"] += 1

        # Get conflicting roles
        primary_role = role_states.get(conflict.primary_entity_id)
        secondary_role = role_states.get(conflict.secondary_entity_id) if conflict.secondary_entity_id else None

        if not primary_role:
            return {'outcome': NegotiationOutcome.IMPASSE, 'resolution_level': 0.0}

        negotiation_result = {
            'outcome': NegotiationOutcome.IMPASSE,
            'resolution_level': 0.0,
            'tension_reduced': 0.0,
            'negotiation_rounds': 1,
            'compromise_reached': False
        }

        # Simulate negotiation rounds
        max_rounds = 5
        current_intensity = conflict.intensity

        for round_num in range(max_rounds):
            # Negotiation effectiveness based on role stability and actor coherence
            negotiation_power = (primary_role.stability_index +
                               (secondary_role.stability_index if secondary_role else primary_role.stability_index)) / 2.0
            negotiation_effectiveness = negotiation_power * actor_state.identity_coherence

            # Reduce conflict intensity
            intensity_reduction = current_intensity * negotiation_effectiveness * 0.2
            current_intensity -= intensity_reduction

            negotiation_result['negotiation_rounds'] += 1

            # Check for resolution
            if current_intensity < 0.3:
                negotiation_result['outcome'] = NegotiationOutcome.FULL_RESOLUTION
                negotiation_result['resolution_level'] = 1.0 - current_intensity
                negotiation_result['compromise_reached'] = True
                break
            elif current_intensity < 0.6:
                negotiation_result['outcome'] = NegotiationOutcome.PARTIAL_RESOLUTION
                negotiation_result['resolution_level'] = 1.0 - current_intensity
                negotiation_result['compromise_reached'] = True
                break

            # Small chance of escalation each round
            if np.random.random() < 0.1:
                negotiation_result['outcome'] = NegotiationOutcome.ESCALATION
                break

        negotiation_result['tension_reduced'] = conflict.intensity - current_intensity

        return negotiation_result

    def _apply_priority_adjustment_strategy(self, conflict: ConflictState,
                                          role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Apply priority adjustment to resolve conflicts."""
        primary_role = role_states.get(conflict.primary_entity_id)
        secondary_role = role_states.get(conflict.secondary_entity_id) if conflict.secondary_entity_id else None

        if not primary_role or not secondary_role:
            return {'outcome': NegotiationOutcome.IMPASSE, 'resolution_level': 0.0}

        # Calculate priority adjustment
        priority_diff = abs(primary_role.base_priority - secondary_role.base_priority)
        adjustment_needed = priority_diff * 0.3  # Reduce difference by 30%

        # Adjust priorities to reduce conflict
        if primary_role.base_priority > secondary_role.base_priority:
            primary_role.current_priority -= adjustment_needed * 0.5
            secondary_role.current_priority += adjustment_needed * 0.5
        else:
            primary_role.current_priority += adjustment_needed * 0.5
            secondary_role.current_priority -= adjustment_needed * 0.5

        # Ensure priorities stay in valid range
        primary_role.current_priority = max(0.0, min(1.0, primary_role.current_priority))
        secondary_role.current_priority = max(0.0, min(1.0, secondary_role.current_priority))

        # Calculate resolution effectiveness
        new_priority_diff = abs(primary_role.current_priority - secondary_role.current_priority)
        resolution_level = 1.0 - (new_priority_diff / priority_diff) if priority_diff > 0 else 1.0

        return {
            'outcome': NegotiationOutcome.FULL_RESOLUTION if resolution_level > 0.8 else NegotiationOutcome.PARTIAL_RESOLUTION,
            'resolution_level': resolution_level,
            'tension_reduced': conflict.intensity * resolution_level * 0.5
        }

    def _apply_load_redistribution_strategy(self, conflict: ConflictState,
                                          role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Apply load redistribution to resolve capacity conflicts."""
        primary_role = role_states.get(conflict.primary_entity_id)
        secondary_role = role_states.get(conflict.secondary_entity_id) if conflict.secondary_entity_id else None

        if not primary_role:
            return {'outcome': NegotiationOutcome.IMPASSE, 'resolution_level': 0.0}

        # Calculate load redistribution
        total_load = primary_role.current_load + (secondary_role.current_load if secondary_role else 0)
        total_capacity = primary_role.max_load + (secondary_role.max_load if secondary_role else primary_role.max_load)

        if total_capacity == 0:
            return {'outcome': NegotiationOutcome.IMPASSE, 'resolution_level': 0.0}

        # Optimal load distribution
        optimal_primary_load = total_load * (primary_role.max_load / total_capacity)
        optimal_secondary_load = total_load * (secondary_role.max_load / total_capacity) if secondary_role else 0

        # Apply redistribution
        load_transfer = (primary_role.current_load - optimal_primary_load) * 0.5  # Gradual adjustment

        primary_role.current_load -= load_transfer
        if secondary_role:
            secondary_role.current_load += load_transfer

        # Calculate resolution effectiveness
        new_load_imbalance = abs(primary_role.current_load / primary_role.max_load - 0.8)  # Target 80% utilization
        if secondary_role:
            new_load_imbalance += abs(secondary_role.current_load / secondary_role.max_load - 0.8)

        resolution_level = max(0.0, 1.0 - new_load_imbalance)

        return {
            'outcome': NegotiationOutcome.FULL_RESOLUTION if resolution_level > 0.7 else NegotiationOutcome.PARTIAL_RESOLUTION,
            'resolution_level': resolution_level,
            'tension_reduced': conflict.intensity * resolution_level * 0.6
        }

    def _apply_role_specialization_strategy(self, conflict: ConflictState,
                                          role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Apply role specialization to resolve resource conflicts."""
        primary_role = role_states.get(conflict.primary_entity_id)
        secondary_role = role_states.get(conflict.secondary_entity_id) if conflict.secondary_entity_id else None

        if not primary_role or not secondary_role:
            return {'outcome': NegotiationOutcome.IMPASSE, 'resolution_level': 0.0}

        # Implement specialization by adjusting role priorities and loads
        # Primary role takes more of certain obligations, secondary takes others
        specialization_factor = 0.3

        # Adjust loads to create specialization
        load_transfer = primary_role.current_load * specialization_factor * 0.5
        primary_role.current_load -= load_transfer
        secondary_role.current_load += load_transfer

        # Adjust priorities to reinforce specialization
        priority_transfer = abs(primary_role.base_priority - secondary_role.base_priority) * specialization_factor
        if primary_role.base_priority > secondary_role.base_priority:
            primary_role.current_priority += priority_transfer * 0.5
            secondary_role.current_priority -= priority_transfer * 0.5
        else:
            primary_role.current_priority -= priority_transfer * 0.5
            secondary_role.current_priority += priority_transfer * 0.5

        # Ensure valid ranges
        primary_role.current_priority = max(0.0, min(1.0, primary_role.current_priority))
        secondary_role.current_priority = max(0.0, min(1.0, secondary_role.current_priority))

        resolution_level = specialization_factor * 1.5  # Specialization provides good resolution

        return {
            'outcome': NegotiationOutcome.FULL_RESOLUTION,
            'resolution_level': min(1.0, resolution_level),
            'tension_reduced': conflict.intensity * resolution_level * 0.7
        }

    def _apply_compromise_strategy(self, conflict: ConflictState, role_states: Dict[int, RoleState],
                                 actor_state: ActorState) -> Dict[str, Any]:
        """Apply compromise strategy involving actor-level decisions."""
        self.performance_metrics["compromise_calculations"] += 1

        # Compromise involves finding middle ground acceptable to both roles
        compromise_effectiveness = actor_state.identity_coherence * 0.8  # Coherence affects compromise ability

        # Calculate compromise point
        compromise_level = conflict.intensity * (1.0 - compromise_effectiveness * 0.5)

        # Apply compromise effects
        primary_role = role_states.get(conflict.primary_entity_id)
        if primary_role:
            # Reduce activation slightly as part of compromise
            activation_reduction = primary_role.activation_level * compromise_effectiveness * 0.2
            primary_role.activation_level -= activation_reduction

        resolution_level = 1.0 - compromise_level

        return {
            'outcome': NegotiationOutcome.FULL_RESOLUTION if resolution_level > 0.6 else NegotiationOutcome.PARTIAL_RESOLUTION,
            'resolution_level': resolution_level,
            'tension_reduced': conflict.intensity * resolution_level * 0.4,
            'compromise_reached': True
        }

    def _update_strategy_effectiveness(self, strategy: ResolutionStrategy, outcome: NegotiationOutcome):
        """Update strategy effectiveness tracking."""
        self.strategy_effectiveness[strategy]['attempts'] += 1

        if outcome in [NegotiationOutcome.FULL_RESOLUTION, NegotiationOutcome.PARTIAL_RESOLUTION]:
            self.strategy_effectiveness[strategy]['successes'] += 1

    def _record_resolution_attempt(self, conflict: ConflictState, attempt_result: Dict[str, Any], actor_id: int):
        """Record resolution attempt for learning."""
        resolution_record = {
            'conflict_id': conflict.conflict_id,
            'strategy': attempt_result['strategy_used'],
            'outcome': attempt_result['outcome'].value,
            'resolution_level': attempt_result['resolution_level'],
            'timestamp': attempt_result['attempt_timestamp']
        }

        self.resolution_history[actor_id].append(resolution_record)

        # Maintain history limit
        if len(self.resolution_history[actor_id]) > 100:
            self.resolution_history[actor_id] = self.resolution_history[actor_id][-50:]

    def batch_resolve_conflicts(self, conflicts: List[ConflictState], role_states: Dict[int, RoleState],
                              actor_state: ActorState, max_iterations: int = 10) -> Dict[str, Any]:
        """
        Attempt to resolve multiple conflicts simultaneously with dependency awareness.

        Args:
            conflicts: List of conflicts to resolve
            role_states: Current role states
            actor_state: Actor state
            max_iterations: Maximum resolution iterations

        Returns:
            Batch resolution results
        """
        batch_results = {
            'total_conflicts': len(conflicts),
            'resolved_conflicts': 0,
            'partial_resolutions': 0,
            'failed_resolutions': 0,
            'iterations_used': 0,
            'strategy_distribution': {},
            'overall_success_rate': 0.0
        }

        remaining_conflicts = conflicts.copy()
        iteration = 0

        while remaining_conflicts and iteration < max_iterations:
            iteration += 1
            resolved_this_iteration = []

            for conflict in remaining_conflicts:
                # Attempt resolution
                result = self.attempt_conflict_resolution(conflict, role_states, actor_state)

                strategy = result['strategy_used']
                if strategy not in batch_results['strategy_distribution']:
                    batch_results['strategy_distribution'][strategy] = 0
                batch_results['strategy_distribution'][strategy] += 1

                if result['outcome'] == NegotiationOutcome.FULL_RESOLUTION:
                    batch_results['resolved_conflicts'] += 1
                    resolved_this_iteration.append(conflict)
                elif result['outcome'] == NegotiationOutcome.PARTIAL_RESOLUTION:
                    batch_results['partial_resolutions'] += 1
                    resolved_this_iteration.append(conflict)
                # Failed resolutions stay in the list for another attempt

            # Remove resolved conflicts
            for resolved in resolved_this_iteration:
                remaining_conflicts.remove(resolved)

        batch_results['failed_resolutions'] = len(remaining_conflicts)
        batch_results['iterations_used'] = iteration
        batch_results['overall_success_rate'] = (batch_results['resolved_conflicts'] + batch_results['partial_resolutions']) / batch_results['total_conflicts']

        return batch_results

    def learn_from_resolution_patterns(self, actor_id: int) -> Dict[str, Any]:
        """Learn from past resolution attempts to improve future strategies."""
        history = self.resolution_history.get(actor_id, [])

        if len(history) < 5:
            return {'learning_insights': 'insufficient_data'}

        learning_insights = {
            'best_performing_strategy': None,
            'strategy_success_rates': {},
            'outcome_patterns': {},
            'recommended_strategies': []
        }

        # Analyze strategy performance
        strategy_performance = defaultdict(lambda: {'attempts': 0, 'successes': 0})

        for record in history:
            strategy = record['strategy']
            outcome = record['outcome']

            strategy_performance[strategy]['attempts'] += 1
            if outcome in ['full_resolution', 'partial_resolution']:
                strategy_performance[strategy]['successes'] += 1

        # Calculate success rates
        for strategy, performance in strategy_performance.items():
            success_rate = performance['successes'] / performance['attempts']
            learning_insights['strategy_success_rates'][strategy] = success_rate

        # Find best performing strategy
        if learning_insights['strategy_success_rates']:
            best_strategy = max(learning_insights['strategy_success_rates'].items(), key=lambda x: x[1])[0]
            learning_insights['best_performing_strategy'] = best_strategy

        # Analyze outcome patterns
        outcome_counts = defaultdict(int)
        for record in history:
            outcome_counts[record['outcome']] += 1

        learning_insights['outcome_patterns'] = dict(outcome_counts)

        # Generate recommendations
        successful_strategies = [s for s, rate in learning_insights['strategy_success_rates'].items() if rate > 0.6]
        learning_insights['recommended_strategies'] = successful_strategies

        return learning_insights

    def predict_resolution_success(self, conflict: ConflictState, role_states: Dict[int, RoleState],
                                 actor_state: ActorState, strategy: ResolutionStrategy) -> float:
        """
        Predict the success probability of resolving a conflict with a specific strategy.

        Args:
            conflict: Conflict to analyze
            role_states: Role states
            actor_state: Actor state
            strategy: Resolution strategy

        Returns:
            Success probability (0.0-1.0)
        """
        # Base success probability from strategy effectiveness
        base_success = self.strategy_effectiveness[strategy]['successes'] / max(1, self.strategy_effectiveness[strategy]['attempts'])

        # Adjust for conflict characteristics
        intensity_factor = 1.0 - conflict.intensity * 0.5  # Higher intensity = lower success
        resolution_probability_factor = conflict.resolution_probability

        # Adjust for role stability
        primary_role = role_states.get(conflict.primary_entity_id)
        stability_factor = primary_role.stability_index if primary_role else 0.5

        # Adjust for actor coherence
        coherence_factor = actor_state.identity_coherence

        # Strategy-specific adjustments
        strategy_factor = 1.0
        if strategy == ResolutionStrategy.NEGOTIATION:
            strategy_factor = 0.8 + coherence_factor * 0.4
        elif strategy == ResolutionStrategy.COMPROMISE:
            strategy_factor = coherence_factor * 0.8
        elif strategy == ResolutionStrategy.PRIORITY_ADJUSTMENT:
            strategy_factor = 0.9
        elif strategy == ResolutionStrategy.LOAD_REDISTRIBUTION:
            strategy_factor = stability_factor * 0.9

        predicted_success = (base_success * 0.3 +
                           intensity_factor * 0.2 +
                           resolution_probability_factor * 0.2 +
                           stability_factor * 0.15 +
                           coherence_factor * 0.15) * strategy_factor

        return max(0.0, min(1.0, predicted_success))

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
