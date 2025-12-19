"""
TensionField Activation Engine

Advanced activation dynamics for roles, contexts, and system components.
Handles activation triggers, propagation, maintenance, and deactivation patterns.

Target: Comprehensive activation mechanics and lifecycle management.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import RoleState, ContextState, ActorState
from ..config import config

logger = logging.getLogger(__name__)


class ActivationTrigger(Enum):
    """Types of activation triggers."""
    EXTERNAL_STIMULUS = "external_stimulus"
    INTERNAL_NEED = "internal_need"
    CONTEXT_CHANGE = "context_change"
    SOCIAL_CUE = "social_cue"
    RESOURCE_AVAILABILITY = "resource_availability"
    GOAL_ACTIVATION = "goal_activation"


class ActivationPattern(Enum):
    """Patterns of activation behavior."""
    GRADUAL = "gradual"
    SUDDEN = "sudden"
    OSCILLATING = "oscillating"
    PERSISTENT = "persistent"
    TRANSIENT = "transient"


class ActivationEngine:
    """
    Comprehensive activation management engine handling:

    - Trigger-based activation initiation
    - Activation propagation through networks
    - Activation pattern recognition and adaptation
    - Activation maintenance and decay
    - Deactivation triggers and graceful shutdown
    - Cross-component activation coordination
    """

    def __init__(self):
        self.activation_params = config.get_engine_params("role_engine")
        self.capacity_params = config.simulation
        self.activation_history = defaultdict(list)
        self.trigger_patterns = {}
        self.performance_metrics = {
            "activation_events": 0,
            "deactivation_events": 0,
            "trigger_processing": 0,
            "pattern_recognition": 0,
            "propagation_events": 0,
            "maintenance_cycles": 0
        }

    def process_activation_triggers(self, triggers: List[Dict[str, Any]], role_states: Dict[int, RoleState],
                                  context_states: Dict[int, ContextState], actor_state: ActorState) -> Dict[str, Any]:
        """
        Process activation triggers and update component states accordingly.

        Args:
            triggers: List of activation triggers
            role_states: Current role states
            context_states: Current context states
            actor_state: Actor state

        Returns:
            Trigger processing results
        """
        self.performance_metrics["trigger_processing"] += 1

        trigger_results = {
            'processed_triggers': len(triggers),
            'activated_components': [],
            'deactivated_components': [],
            'propagation_events': [],
            'activation_changes': {},
            'trigger_effectiveness': {}
        }

        for trigger in triggers:
            trigger_result = self._process_single_trigger(trigger, role_states, context_states, actor_state)
            trigger_results['activated_components'].extend(trigger_result.get('activated', []))
            trigger_results['deactivated_components'].extend(trigger_result.get('deactivated', []))
            trigger_results['propagation_events'].extend(trigger_result.get('propagation', []))
            trigger_results['activation_changes'].update(trigger_result.get('changes', {}))

        # Remove duplicates
        trigger_results['activated_components'] = list(set(trigger_results['activated_components']))
        trigger_results['deactivated_components'] = list(set(trigger_results['deactivated_components']))

        # Calculate trigger effectiveness
        for trigger in triggers:
            trigger_id = trigger.get('id', 'unknown')
            effectiveness = self._calculate_trigger_effectiveness(trigger, trigger_results)
            trigger_results['trigger_effectiveness'][trigger_id] = effectiveness

        return trigger_results

    def _process_single_trigger(self, trigger: Dict[str, Any], role_states: Dict[int, RoleState],
                              context_states: Dict[int, ContextState], actor_state: ActorState) -> Dict[str, Any]:
        """Process a single activation trigger."""
        trigger_type = trigger.get('type', ActivationTrigger.EXTERNAL_STIMULUS)
        target_components = trigger.get('targets', [])
        trigger_intensity = trigger.get('intensity', 1.0)

        trigger_result = {
            'activated': [],
            'deactivated': [],
            'propagation': [],
            'changes': {}
        }

        # Process based on trigger type
        if trigger_type == ActivationTrigger.EXTERNAL_STIMULUS:
            result = self._process_external_stimulus_trigger(target_components, trigger_intensity, role_states, context_states)
        elif trigger_type == ActivationTrigger.INTERNAL_NEED:
            result = self._process_internal_need_trigger(target_components, trigger_intensity, role_states, actor_state)
        elif trigger_type == ActivationTrigger.CONTEXT_CHANGE:
            result = self._process_context_change_trigger(target_components, trigger_intensity, context_states)
        elif trigger_type == ActivationTrigger.SOCIAL_CUE:
            result = self._process_social_cue_trigger(target_components, trigger_intensity, role_states)
        else:
            result = {'activated': [], 'deactivated': [], 'changes': {}}

        trigger_result.update(result)

        # Check for activation propagation
        propagation_result = self._check_activation_propagation(trigger_result['activated'], role_states, context_states)
        trigger_result['propagation'].extend(propagation_result)

        return trigger_result

    def _process_external_stimulus_trigger(self, targets: List[str], intensity: float,
                                        role_states: Dict[int, RoleState], context_states: Dict[int, ContextState]) -> Dict[str, Any]:
        """Process external stimulus activation trigger."""
        activated = []
        changes = {}

        for target in targets:
            if target.startswith('role_'):
                role_id = int(target.split('_')[1])
                if role_id in role_states:
                    role = role_states[role_id]
                    activation_boost = intensity * 0.3

                    old_activation = role.activation_level
                    role.activation_level = min(1.0, role.activation_level + activation_boost)
                    changes[target] = role.activation_level - old_activation

                    if role.activation_level > 0.1:  # Activation threshold
                        activated.append(target)

            elif target.startswith('context_'):
                context_id = int(target.split('_')[1])
                if context_id in context_states:
                    context = context_states[context_id]
                    intensity_boost = intensity * 0.4

                    old_intensity = context.current_intensity
                    context.current_intensity = min(3.0, context.current_intensity + intensity_boost)
                    changes[target] = context.current_intensity - old_intensity

                    if context.current_intensity > 0.5:  # Activation threshold
                        activated.append(target)

        return {'activated': activated, 'deactivated': [], 'changes': changes}

    def _process_internal_need_trigger(self, targets: List[str], intensity: float,
                                    role_states: Dict[int, RoleState], actor_state: ActorState) -> Dict[str, Any]:
        """Process internal need activation trigger."""
        activated = []
        changes = {}

        for target in targets:
            if target.startswith('role_'):
                role_id = int(target.split('_')[1])
                if role_id in role_states:
                    role = role_states[role_id]

                    # Internal need activation based on role relevance to actor state
                    capacity_pressure = 1.0 - (actor_state.current_capacity / actor_state.base_capacity)
                    tension_pressure = actor_state.current_tension / actor_state.tension_threshold

                    activation_boost = intensity * (capacity_pressure * 0.4 + tension_pressure * 0.6)

                    old_activation = role.activation_level
                    role.activation_level = min(1.0, role.activation_level + activation_boost)
                    changes[target] = role.activation_level - old_activation

                    if role.activation_level > 0.15:  # Higher threshold for internal needs
                        activated.append(target)

        return {'activated': activated, 'deactivated': [], 'changes': changes}

    def _process_context_change_trigger(self, targets: List[str], intensity: float,
                                     context_states: Dict[int, ContextState]) -> Dict[str, Any]:
        """Process context change activation trigger."""
        activated = []
        changes = {}

        for target in targets:
            if target.startswith('context_'):
                context_id = int(target.split('_')[1])
                if context_id in context_states:
                    context = context_states[context_id]

                    # Context change triggers full activation
                    old_intensity = context.current_intensity
                    context.current_intensity = intensity * context.base_pressure
                    context.is_active = True
                    context.activation_step = 0  # Reset activation step

                    changes[target] = context.current_intensity - old_intensity
                    activated.append(target)

        return {'activated': activated, 'deactivated': [], 'changes': changes}

    def _process_social_cue_trigger(self, targets: List[str], intensity: float,
                                 role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Process social cue activation trigger."""
        activated = []
        changes = {}

        for target in targets:
            if target.startswith('role_'):
                role_id = int(target.split('_')[1])
                if role_id in role_states:
                    role = role_states[role_id]

                    # Social cues have moderate activation effect
                    activation_boost = intensity * 0.25

                    old_activation = role.activation_level
                    role.activation_level = min(1.0, role.activation_level + activation_boost)
                    changes[target] = role.activation_level - old_activation

                    if role.activation_level > 0.12:
                        activated.append(target)

        return {'activated': activated, 'deactivated': [], 'changes': changes}

    def _check_activation_propagation(self, activated_components: List[str], role_states: Dict[int, RoleState],
                                    context_states: Dict[int, ContextState]) -> List[Dict[str, Any]]:
        """Check for activation propagation to connected components."""
        self.performance_metrics["propagation_events"] += 1

        propagation_events = []

        for component in activated_components:
            connected_components = self._find_connected_components(component, role_states, context_states)

            for connected in connected_components:
                if connected not in activated_components:
                    # Propagate activation with decay
                    propagation_intensity = 0.3  # Propagation strength

                    if connected.startswith('role_'):
                        role_id = int(connected.split('_')[1])
                        if role_id in role_states:
                            role = role_states[role_id]
                            old_activation = role.activation_level
                            role.activation_level = min(1.0, role.activation_level + propagation_intensity)

                            propagation_events.append({
                                'from': component,
                                'to': connected,
                                'intensity': propagation_intensity,
                                'activation_change': role.activation_level - old_activation
                            })

        return propagation_events

    def _find_connected_components(self, component: str, role_states: Dict[int, RoleState],
                                 context_states: Dict[int, ContextState]) -> List[str]:
        """Find components connected to the given component for activation propagation."""
        connected = []

        if component.startswith('role_'):
            role_id = int(component.split('_')[1])

            # Find contexts that influence this role
            for ctx_id, context in context_states.items():
                if role_id in context.role_modifiers:
                    connected.append(f"context_{ctx_id}")

            # Find roles with similar priorities (potential conflict/connection)
            if role_id in role_states:
                source_role = role_states[role_id]
                for other_id, other_role in role_states.items():
                    if other_id != role_id:
                        priority_diff = abs(source_role.base_priority - other_role.base_priority)
                        if priority_diff < 0.3:  # Similar priorities
                            connected.append(f"role_{other_id}")

        elif component.startswith('context_'):
            context_id = int(component.split('_')[1])

            # Find roles influenced by this context
            if context_id in context_states:
                context = context_states[context_id]
                for role_id in context.role_modifiers.keys():
                    connected.append(f"role_{role_id}")

        return connected

    def _calculate_trigger_effectiveness(self, trigger: Dict[str, Any], trigger_results: Dict[str, Any]) -> float:
        """Calculate effectiveness of a trigger."""
        trigger_id = trigger.get('id', 'unknown')
        targets = trigger.get('targets', [])

        activated_count = sum(1 for component in trigger_results['activated_components']
                            if component in targets)

        if not targets:
            return 0.0

        effectiveness = activated_count / len(targets)

        # Bonus for propagation effects
        propagation_bonus = len(trigger_results['propagation_events']) * 0.1

        return min(1.0, effectiveness + propagation_bonus)

    def maintain_activation_levels(self, role_states: Dict[int, RoleState], context_states: Dict[int, ContextState],
                                 actor_state: ActorState, dt: float) -> Dict[str, Any]:
        """
        Maintain activation levels with decay and reinforcement mechanisms.

        Args:
            role_states: Current role states
            context_states: Current context states
            actor_state: Actor state
            dt: Time step

        Returns:
            Maintenance results
        """
        self.performance_metrics["maintenance_cycles"] += 1

        maintenance_results = {
            'decay_events': [],
            'reinforcement_events': [],
            'deactivation_events': [],
            'stability_changes': {},
            'maintenance_cost': 0.0
        }

        # Maintain role activations
        for role_id, role_state in role_states.items():
            maintenance_result = self._maintain_role_activation(role_state, actor_state, dt)
            maintenance_results['decay_events'].extend(maintenance_result.get('decay_events', []))
            maintenance_results['reinforcement_events'].extend(maintenance_result.get('reinforcement_events', []))
            maintenance_results['deactivation_events'].extend(maintenance_result.get('deactivation_events', []))
            maintenance_results['stability_changes'].update(maintenance_result.get('stability_changes', {}))
            maintenance_results['maintenance_cost'] += maintenance_result.get('maintenance_cost', 0.0)

        # Maintain context activations
        for context_id, context_state in context_states.items():
            maintenance_result = self._maintain_context_activation(context_state, dt)
            maintenance_results['decay_events'].extend(maintenance_result.get('decay_events', []))
            maintenance_results['reinforcement_events'].extend(maintenance_result.get('reinforcement_events', []))
            maintenance_results['deactivation_events'].extend(maintenance_result.get('deactivation_events', []))
            maintenance_results['maintenance_cost'] += maintenance_result.get('maintenance_cost', 0.0)

        return maintenance_results

    def _maintain_role_activation(self, role_state: RoleState, actor_state: ActorState, dt: float) -> Dict[str, Any]:
        """Maintain activation level for a single role."""
        maintenance_result = {
            'decay_events': [],
            'reinforcement_events': [],
            'deactivation_events': [],
            'stability_changes': {},
            'maintenance_cost': 0.0
        }

        # Natural decay
        decay_rate = 0.05  # Base decay rate
        decay_amount = role_state.activation_level * decay_rate * dt

        old_activation = role_state.activation_level
        role_state.activation_level = max(0.0, role_state.activation_level - decay_amount)

        if decay_amount > 0.01:
            maintenance_result['decay_events'].append({
                'component': f"role_{role_state.role_id}",
                'decay_amount': decay_amount
            })

        # Reinforcement based on actor needs
        reinforcement_needed = self._calculate_role_reinforcement_need(role_state, actor_state)

        if reinforcement_needed > 0.1:
            reinforcement_amount = reinforcement_needed * 0.1 * dt
            role_state.activation_level = min(1.0, role_state.activation_level + reinforcement_amount)

            maintenance_result['reinforcement_events'].append({
                'component': f"role_{role_state.role_id}",
                'reinforcement_amount': reinforcement_amount,
                'reason': 'actor_need_alignment'
            })

        # Check for deactivation
        if role_state.activation_level < 0.05 and old_activation >= 0.05:
            maintenance_result['deactivation_events'].append(f"role_{role_state.role_id}")

        # Calculate maintenance cost
        maintenance_result['maintenance_cost'] = decay_amount * 0.1  # Cost proportional to decay

        # Track stability changes
        activation_change = role_state.activation_level - old_activation
        maintenance_result['stability_changes'][f"role_{role_state.role_id}"] = activation_change

        return maintenance_result

    def _maintain_context_activation(self, context_state: ContextState, dt: float) -> Dict[str, Any]:
        """Maintain activation level for a single context."""
        maintenance_result = {
            'decay_events': [],
            'reinforcement_events': [],
            'deactivation_events': [],
            'stability_changes': {},
            'maintenance_cost': 0.0
        }

        # Context maintenance is handled by context.update_intensity()
        # This function just tracks maintenance events
        old_intensity = context_state.current_intensity

        # Contexts have their own decay built in, so we just track changes
        intensity_change = context_state.current_intensity - old_intensity

        if intensity_change < -0.01:  # Decay occurred
            maintenance_result['decay_events'].append({
                'component': f"context_{context_state.context_id}",
                'decay_amount': -intensity_change
            })

        # Check for deactivation
        if not context_state.is_active and old_intensity > 0.1:
            maintenance_result['deactivation_events'].append(f"context_{context_state.context_id}")

        # Calculate maintenance cost (contexts are cheaper to maintain than roles)
        maintenance_result['maintenance_cost'] = abs(intensity_change) * 0.05

        # Track stability changes
        maintenance_result['stability_changes'][f"context_{context_state.context_id}"] = intensity_change

        return maintenance_result

    def _calculate_role_reinforcement_need(self, role_state: RoleState, actor_state: ActorState) -> float:
        """Calculate how much reinforcement a role needs."""
        # Reinforcement based on role importance and current actor state
        role_importance = role_state.base_priority

        # Actor capacity pressure increases reinforcement needs
        capacity_ratio = actor_state.current_capacity / actor_state.base_capacity
        capacity_pressure = max(0, 1.0 - capacity_ratio)

        # Tension increases reinforcement needs for high-priority roles
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold
        tension_pressure = tension_ratio if role_importance > 0.7 else tension_ratio * 0.5

        reinforcement_need = (capacity_pressure * 0.4 + tension_pressure * 0.6) * role_importance

        return min(1.0, reinforcement_need)

    def analyze_activation_patterns(self, component_history: Dict[str, List[Tuple[datetime, float]]],
                                  time_window: int = 50) -> Dict[str, Any]:
        """
        Analyze activation patterns for components.

        Args:
            component_history: Historical activation data
            time_window: Analysis time window

        Returns:
            Pattern analysis results
        """
        self.performance_metrics["pattern_recognition"] += 1

        pattern_analysis = {
            'component_patterns': {},
            'system_patterns': {},
            'pattern_stability': {},
            'activation_correlations': {}
        }

        for component_id, history in component_history.items():
            if len(history) < 5:
                continue

            recent_history = history[-time_window:] if len(history) > time_window else history
            activations = [activation for _, activation in recent_history]

            # Analyze individual component patterns
            component_pattern = self._analyze_component_activation_pattern(activations)
            pattern_analysis['component_patterns'][component_id] = component_pattern

        # Analyze system-wide patterns
        all_activations = []
        for history in component_history.values():
            recent_history = history[-time_window:] if len(history) > time_window else history
            all_activations.extend([activation for _, activation in recent_history])

        if all_activations:
            pattern_analysis['system_patterns'] = self._analyze_system_activation_pattern(all_activations)

        # Calculate pattern stability
        for component_id, pattern in pattern_analysis['component_patterns'].items():
            stability = self._calculate_pattern_stability(component_history[component_id])
            pattern_analysis['pattern_stability'][component_id] = stability

        return pattern_analysis

    def _analyze_component_activation_pattern(self, activations: List[float]) -> Dict[str, Any]:
        """Analyze activation pattern for a single component."""
        pattern_info = {
            'dominant_pattern': ActivationPattern.GRADUAL,
            'activation_volatility': 0.0,
            'average_activation': 0.0,
            'peak_frequency': 0.0,
            'trend': 'stable'
        }

        if not activations:
            return pattern_info

        pattern_info['average_activation'] = np.mean(activations)
        pattern_info['activation_volatility'] = np.std(activations)

        # Detect pattern type
        if len(activations) >= 3:
            # Check for sudden changes (spikes)
            diffs = np.abs(np.diff(activations))
            sudden_changes = sum(1 for d in diffs if d > 0.3)

            if sudden_changes / len(diffs) > 0.3:
                pattern_info['dominant_pattern'] = ActivationPattern.SUDDEN
            elif pattern_info['activation_volatility'] > 0.2:
                pattern_info['dominant_pattern'] = ActivationPattern.OSCILLATING
            elif pattern_info['average_activation'] > 0.7:
                pattern_info['dominant_pattern'] = ActivationPattern.PERSISTENT
            elif pattern_info['average_activation'] < 0.3:
                pattern_info['dominant_pattern'] = ActivationPattern.TRANSIENT

        # Calculate trend
        if len(activations) >= 5:
            trend = np.polyfit(range(len(activations)), activations, 1)[0]
            if trend > 0.001:
                pattern_info['trend'] = 'increasing'
            elif trend < -0.001:
                pattern_info['trend'] = 'decreasing'

        return pattern_info

    def _analyze_system_activation_pattern(self, all_activations: List[float]) -> Dict[str, Any]:
        """Analyze activation patterns across the entire system."""
        system_pattern = {
            'system_volatility': np.std(all_activations),
            'system_average': np.mean(all_activations),
            'high_activation_components': 0,
            'activation_synchronization': 0.0
        }

        # Count high activation components (simplified)
        system_pattern['high_activation_components'] = sum(1 for act in all_activations if act > 0.7)

        # Calculate activation synchronization (how synchronized activations are)
        # Simplified: use correlation of activation levels
        if len(all_activations) > 10:
            # Group by time steps (assuming same length histories)
            # This is a simplification - real implementation would align timestamps
            system_pattern['activation_synchronization'] = 1.0 - system_pattern['system_volatility']

        return system_pattern

    def _calculate_pattern_stability(self, history: List[Tuple[datetime, float]]) -> float:
        """Calculate stability of activation pattern over time."""
        if len(history) < 10:
            return 0.5  # Default moderate stability

        activations = [activation for _, activation in history]

        # Pattern stability based on consistency of statistical properties
        window_size = min(10, len(activations) // 3)

        if len(activations) < window_size * 2:
            return 0.5

        # Compare statistical properties across windows
        windows = [activations[i:i + window_size] for i in range(0, len(activations) - window_size + 1, window_size)]

        if len(windows) < 2:
            return 0.5

        window_means = [np.mean(window) for window in windows]
        window_stds = [np.std(window) for window in windows]

        # Stability = 1 - coefficient of variation of means
        mean_variation = np.std(window_means) / (np.mean(window_means) + 0.001)
        stability = 1.0 - min(1.0, mean_variation)

        return stability

    def predict_activation_changes(self, component_id: str, current_activation: float,
                                 historical_pattern: List[Tuple[datetime, float]],
                                 prediction_steps: int = 10) -> Dict[str, Any]:
        """
        Predict future activation changes for a component.

        Args:
            component_id: Component identifier
            current_activation: Current activation level
            historical_pattern: Historical activation data
            prediction_steps: Number of steps to predict

        Returns:
            Activation predictions
        """
        predictions = {
            'predicted_activations': [],
            'confidence_intervals': [],
            'pattern_continuation': 0.0,
            'likely_triggers': []
        }

        if len(historical_pattern) < 3:
            # Fallback: assume stability
            predictions['predicted_activations'] = [current_activation] * prediction_steps
            predictions['pattern_continuation'] = 0.5
            return predictions

        activations = [activation for _, activation in historical_pattern]

        # Simple trend-based prediction
        if len(activations) >= 3:
            trend = np.polyfit(range(len(activations)), activations, 1)[0]

            for step in range(1, prediction_steps + 1):
                predicted = current_activation + trend * step
                predicted = max(0.0, min(1.0, predicted))  # Clamp to valid range

                predictions['predicted_activations'].append(predicted)

                # Simple confidence interval
                volatility = np.std(activations[-10:]) if len(activations) > 10 else 0.1
                confidence_range = volatility * 1.96  # 95% confidence interval approximation
                predictions['confidence_intervals'].append({
                    'lower': max(0.0, predicted - confidence_range),
                    'upper': min(1.0, predicted + confidence_range)
                })

        # Estimate pattern continuation probability
        if len(activations) >= 5:
            recent_trend = np.polyfit(range(len(activations[-5:])), activations[-5:], 1)[0]
            predictions['pattern_continuation'] = min(1.0, abs(recent_trend) * 10)  # Scale trend to probability

        return predictions

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
