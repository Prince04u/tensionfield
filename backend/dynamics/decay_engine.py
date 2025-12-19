"""
TensionField Decay Engine

Advanced decay dynamics for tension, activation, and system state degradation.
Manages controlled decay, recovery dynamics, and adaptive decay rates.

Target: Comprehensive decay and recovery mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState, TensionVector
from ..config import config

logger = logging.getLogger(__name__)


class DecayType(Enum):
    """Types of decay processes."""
    EXPONENTIAL = "exponential"
    LINEAR = "linear"
    STEPWISE = "stepwise"
    OSCILLATORY = "oscillatory"
    CONDITIONAL = "conditional"


class DecayTrigger(Enum):
    """Triggers for decay processes."""
    TIME_BASED = "time_based"
    ACTIVITY_BASED = "activity_based"
    STRESS_BASED = "stress_based"
    RESOURCE_BASED = "resource_based"
    EXTERNAL_CUE = "external_cue"


class DecayEngine:
    """
    Comprehensive decay management engine handling:

    - Multi-type decay processes for different system components
    - Adaptive decay rate adjustment based on system state
    - Recovery dynamics and decay reversal mechanisms
    - Decay pattern recognition and optimization
    - Conditional decay triggers and inhibitors
    """

    def __init__(self):
        self.decay_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.decay_rates = {}
        self.decay_history = defaultdict(list)
        self.recovery_patterns = {}
        self.performance_metrics = {
            "decay_calculations": 0,
            "recovery_events": 0,
            "rate_adjustments": 0,
            "pattern_recognition": 0,
            "inhibition_events": 0,
            "reversal_events": 0
        }

    def apply_decay_dynamics(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                           tension_vectors: List[TensionVector], dt: float,
                           decay_triggers: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Apply comprehensive decay dynamics to system components.

        Args:
            actor_state: Current actor state
            role_states: Current role states
            tension_vectors: Active tension vectors
            dt: Time step
            decay_triggers: Optional decay triggers

        Returns:
            Decay application results
        """
        self.performance_metrics["decay_calculations"] += 1

        decay_results = {
            'actor_decay': 0.0,
            'role_decay': {},
            'tension_decay': 0.0,
            'total_decay': 0.0,
            'recovery_applied': 0.0,
            'decay_events': [],
            'recovery_events': []
        }

        # Apply actor decay
        actor_decay = self._apply_actor_decay(actor_state, dt, decay_triggers)
        decay_results['actor_decay'] = actor_decay
        decay_results['total_decay'] += actor_decay

        # Apply role decay
        for role_id, role_state in role_states.items():
            role_decay = self._apply_role_decay(role_state, dt, decay_triggers)
            decay_results['role_decay'][role_id] = role_decay
            decay_results['total_decay'] += role_decay

        # Apply tension decay
        tension_decay = self._apply_tension_decay(tension_vectors, dt)
        decay_results['tension_decay'] = tension_decay
        decay_results['total_decay'] += tension_decay

        # Check for recovery opportunities
        recovery_applied = self._apply_recovery_dynamics(actor_state, role_states, tension_vectors, dt)
        decay_results['recovery_applied'] = recovery_applied

        # Record decay events
        if decay_results['total_decay'] > 0.01:
            decay_results['decay_events'].append({
                'timestamp': datetime.utcnow(),
                'total_decay': decay_results['total_decay'],
                'components': list(decay_results['role_decay'].keys()) + ['actor']
            })

        if recovery_applied > 0.01:
            decay_results['recovery_events'].append({
                'timestamp': datetime.utcnow(),
                'recovery_amount': recovery_applied,
                'trigger': 'system_stabilization'
            })

        return decay_results

    def _apply_actor_decay(self, actor_state: ActorState, dt: float,
                          decay_triggers: Optional[List[Dict[str, Any]]]) -> float:
        """Apply decay to actor state."""
        # Base decay rate
        base_decay_rate = 0.02

        # Adjust for actor state
        capacity_ratio = actor_state.current_capacity / actor_state.base_capacity
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold

        # Higher decay when capacity is high (return to baseline) or tension is low
        capacity_decay = base_decay_rate * (capacity_ratio - 0.8) if capacity_ratio > 0.8 else 0.0
        tension_decay = base_decay_rate * (1.0 - tension_ratio) * 0.5

        # Trigger-based decay adjustments
        trigger_modifier = 1.0
        if decay_triggers:
            for trigger in decay_triggers:
                if trigger.get('target') == 'actor':
                    if trigger.get('type') == DecayTrigger.STRESS_BASED:
                        trigger_modifier *= 1.5  # Increase decay under stress
                    elif trigger.get('type') == DecayTrigger.ACTIVITY_BASED:
                        trigger_modifier *= 0.5  # Reduce decay during activity

        effective_decay_rate = (base_decay_rate + capacity_decay + tension_decay) * trigger_modifier
        decay_amount = effective_decay_rate * dt

        # Apply decay (capacity increases toward baseline, tension decreases)
        old_capacity = actor_state.current_capacity
        old_tension = actor_state.current_tension

        # Capacity decay toward baseline (slight return to base capacity)
        capacity_target = actor_state.base_capacity * 0.95  # Slightly below base
        capacity_decay_amount = (actor_state.current_capacity - capacity_target) * effective_decay_rate * dt
        actor_state.current_capacity -= capacity_decay_amount

        # Tension decay
        tension_decay_amount = actor_state.current_tension * effective_decay_rate * dt
        actor_state.current_tension -= tension_decay_amount

        # Ensure bounds
        actor_state.current_capacity = max(actor_state.base_capacity * 0.5, actor_state.current_capacity)
        actor_state.current_tension = max(0.0, actor_state.current_tension)

        total_decay = abs(capacity_decay_amount) + tension_decay_amount

        return total_decay

    def _apply_role_decay(self, role_state: RoleState, dt: float,
                         decay_triggers: Optional[List[Dict[str, Any]]]) -> float:
        """Apply decay to role state."""
        # Base decay rate for roles
        base_decay_rate = 0.03

        # Adjust based on role state
        activation_decay = role_state.activation_level * base_decay_rate
        load_decay = 0.0

        # Load naturally decays toward zero
        if role_state.current_load > 0:
            load_decay_rate = base_decay_rate * 0.5
            load_decay = role_state.current_load * load_decay_rate * dt
            role_state.current_load = max(0.0, role_state.current_load - load_decay)

        # Activation decays unless reinforced
        activation_decay_amount = activation_decay * dt
        old_activation = role_state.activation_level
        role_state.activation_level = max(0.0, role_state.activation_level - activation_decay_amount)

        # Trigger-based adjustments
        trigger_modifier = 1.0
        if decay_triggers:
            for trigger in decay_triggers:
                if trigger.get('target') == f"role_{role_state.role_id}":
                    if trigger.get('type') == DecayTrigger.ACTIVITY_BASED:
                        # Reduce decay during high activity
                        activity_level = trigger.get('activity_level', 0.5)
                        trigger_modifier *= (1.0 - activity_level)
                    elif trigger.get('type') == DecayTrigger.RESOURCE_BASED:
                        # Increase decay when resources are scarce
                        resource_level = trigger.get('resource_level', 1.0)
                        trigger_modifier *= (2.0 - resource_level)

        effective_decay = (activation_decay_amount + load_decay) * trigger_modifier

        return effective_decay

    def _apply_tension_decay(self, tension_vectors: List[TensionVector], dt: float) -> float:
        """Apply decay to tension vectors."""
        total_decay = 0.0

        # Update each tension vector
        for vector in tension_vectors[:]:  # Copy to avoid modification during iteration
            old_magnitude = vector.magnitude
            vector.apply_decay(dt)
            decay_amount = old_magnitude - vector.magnitude
            total_decay += decay_amount

            # Remove vectors that have decayed below threshold
            if vector.magnitude < 0.001:
                tension_vectors.remove(vector)

        return total_decay

    def _apply_recovery_dynamics(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                               tension_vectors: List[TensionVector], dt: float) -> float:
        """Apply recovery dynamics to counteract decay."""
        self.performance_metrics["recovery_events"] += 1

        total_recovery = 0.0

        # Actor recovery
        actor_recovery = self._apply_actor_recovery(actor_state, dt)
        total_recovery += actor_recovery

        # Role recovery
        for role_state in role_states.values():
            role_recovery = self._apply_role_recovery(role_state, actor_state, dt)
            total_recovery += role_recovery

        # Tension recovery (reduce decay rates)
        tension_recovery = self._apply_tension_recovery(tension_vectors, dt)
        total_recovery += tension_recovery

        return total_recovery

    def _apply_actor_recovery(self, actor_state: ActorState, dt: float) -> float:
        """Apply recovery to actor state."""
        # Recovery occurs when system is stable
        stability_factor = (1.0 - actor_state.current_tension / actor_state.tension_threshold) * actor_state.identity_coherence

        if stability_factor > 0.3:  # Only recover when sufficiently stable
            recovery_rate = 0.01 * stability_factor

            # Capacity recovery toward base capacity
            capacity_gap = actor_state.base_capacity - actor_state.current_capacity
            if capacity_gap > 0:
                capacity_recovery = capacity_gap * recovery_rate * dt
                actor_state.current_capacity += capacity_recovery
                return capacity_recovery

        return 0.0

    def _apply_role_recovery(self, role_state: RoleState, actor_state: ActorState, dt: float) -> float:
        """Apply recovery to role state."""
        # Role recovery based on importance and system stability
        importance_factor = role_state.base_priority
        system_stability = 1.0 - (actor_state.current_tension / actor_state.tension_threshold)

        recovery_potential = importance_factor * system_stability

        if recovery_potential > 0.2 and role_state.activation_level < 0.8:
            recovery_rate = 0.005 * recovery_potential
            activation_recovery = (0.8 - role_state.activation_level) * recovery_rate * dt
            role_state.activation_level += activation_recovery
            return activation_recovery

        return 0.0

    def _apply_tension_recovery(self, tension_vectors: List[TensionVector], dt: float) -> float:
        """Apply tension recovery by reducing decay rates."""
        # Reduce decay rates for tension vectors when system is recovering
        total_decay_reduction = 0.0

        for vector in tension_vectors:
            # Temporarily reduce decay rate (recovery effect)
            original_decay = vector.decay_rate
            recovery_decay = original_decay * 0.8  # 20% reduction

            # Apply recovery decay for this step
            decay_amount = vector.magnitude * recovery_decay * dt
            vector.magnitude = max(0.0, vector.magnitude - decay_amount)
            total_decay_reduction += decay_amount

        return total_decay_reduction

    def adjust_decay_rates(self, system_state: Dict[str, Any], historical_performance: Dict[str, Any],
                          dt: float) -> Dict[str, Any]:
        """
        Adaptively adjust decay rates based on system state and performance.

        Args:
            system_state: Current system state
            historical_performance: Historical performance data
            dt: Time step

        Returns:
            Rate adjustment results
        """
        self.performance_metrics["rate_adjustments"] += 1

        adjustment_results = {
            'rate_changes': {},
            'adjustment_reasoning': [],
            'predicted_impact': {},
            'stability_effect': 0.0
        }

        # Analyze system performance
        current_stability = system_state.get('stability', 0.5)
        current_efficiency = system_state.get('efficiency', 0.5)

        # Adjust based on performance metrics
        if current_stability < 0.4:
            # Increase decay rates to accelerate stabilization
            adjustment_results['rate_changes']['global_decay'] = 1.2  # 20% increase
            adjustment_results['adjustment_reasoning'].append('low_stability_compensation')
        elif current_stability > 0.8:
            # Decrease decay rates to maintain stability
            adjustment_results['rate_changes']['global_decay'] = 0.9  # 10% decrease
            adjustment_results['adjustment_reasoning'].append('high_stability_maintenance')

        if current_efficiency < 0.4:
            # Increase recovery rates to improve efficiency
            adjustment_results['rate_changes']['recovery_rate'] = 1.3  # 30% increase
            adjustment_results['adjustment_reasoning'].append('efficiency_improvement')

        # Calculate predicted impact
        for rate_type, change in adjustment_results['rate_changes'].items():
            impact = self._predict_rate_adjustment_impact(rate_type, change, system_state)
            adjustment_results['predicted_impact'][rate_type] = impact

        # Calculate stability effect
        total_change = sum(abs(change - 1.0) for change in adjustment_results['rate_changes'].values())
        adjustment_results['stability_effect'] = -total_change * 0.1  # Adjustments initially reduce stability

        return adjustment_results

    def _predict_rate_adjustment_impact(self, rate_type: str, change_factor: float,
                                       system_state: Dict[str, Any]) -> Dict[str, Any]:
        """Predict impact of rate adjustment."""
        impact = {
            'stability_change': 0.0,
            'efficiency_change': 0.0,
            'recovery_time': 0.0,
            'side_effects': []
        }

        if rate_type == 'global_decay':
            if change_factor > 1.0:
                # Increased decay
                impact['stability_change'] = 0.1  # Improves stability
                impact['efficiency_change'] = -0.05  # Slightly reduces efficiency
                impact['recovery_time'] = -2.0  # Faster recovery
            else:
                # Decreased decay
                impact['stability_change'] = -0.1  # Reduces stability
                impact['efficiency_change'] = 0.05  # Slightly improves efficiency
                impact['recovery_time'] = 2.0  # Slower recovery
                impact['side_effects'].append('potential_instability')

        elif rate_type == 'recovery_rate':
            if change_factor > 1.0:
                # Increased recovery
                impact['efficiency_change'] = 0.1  # Improves efficiency
                impact['stability_change'] = -0.05  # Slightly reduces stability
                impact['recovery_time'] = -5.0  # Much faster recovery

        return impact

    def manage_conditional_decay(self, decay_conditions: List[Dict[str, Any]],
                               system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """
        Manage conditional decay processes that activate under specific conditions.

        Args:
            decay_conditions: Conditional decay definitions
            system_state: Current system state
            dt: Time step

        Returns:
            Conditional decay results
        """
        conditional_results = {
            'conditions_triggered': [],
            'decay_applied': 0.0,
            'inhibitions_applied': 0.0,
            'conditional_events': []
        }

        for condition in decay_conditions:
            condition_met = self._evaluate_decay_condition(condition, system_state)

            if condition_met:
                conditional_results['conditions_triggered'].append(condition['name'])

                # Apply conditional decay or inhibition
                if condition.get('type') == 'decay_acceleration':
                    decay_amount = self._apply_conditional_decay_acceleration(condition, system_state, dt)
                    conditional_results['decay_applied'] += decay_amount

                elif condition.get('type') == 'decay_inhibition':
                    inhibition_amount = self._apply_conditional_decay_inhibition(condition, system_state, dt)
                    conditional_results['inhibitions_applied'] += inhibition_amount

                conditional_results['conditional_events'].append({
                    'condition': condition['name'],
                    'action': condition.get('type', 'unknown'),
                    'timestamp': datetime.utcnow()
                })

        return conditional_results

    def _evaluate_decay_condition(self, condition: Dict[str, Any], system_state: Dict[str, Any]) -> bool:
        """Evaluate whether a conditional decay condition is met."""
        condition_type = condition.get('condition_type')

        if condition_type == 'tension_threshold':
            threshold = condition.get('threshold', 0.8)
            current_tension = system_state.get('tension', 0.0)
            max_tension = system_state.get('max_tension', 1.0)
            return current_tension / max_tension > threshold

        elif condition_type == 'stability_below':
            threshold = condition.get('threshold', 0.3)
            current_stability = system_state.get('stability', 0.5)
            return current_stability < threshold

        elif condition_type == 'activity_above':
            threshold = condition.get('threshold', 0.8)
            current_activity = system_state.get('activity_level', 0.0)
            return current_activity > threshold

        elif condition_type == 'time_elapsed':
            elapsed = condition.get('elapsed_time', 0)
            current_time = system_state.get('simulation_time', 0)
            return current_time > elapsed

        return False

    def _apply_conditional_decay_acceleration(self, condition: Dict[str, Any],
                                            system_state: Dict[str, Any], dt: float) -> float:
        """Apply conditional decay acceleration."""
        acceleration_factor = condition.get('acceleration_factor', 2.0)
        target_component = condition.get('target_component', 'global')

        # Simplified: accelerate global decay
        base_decay = system_state.get('base_decay_rate', 0.02)
        accelerated_decay = base_decay * acceleration_factor * dt

        # This would normally apply to specific system components
        return accelerated_decay

    def _apply_conditional_decay_inhibition(self, condition: Dict[str, Any],
                                          system_state: Dict[str, Any], dt: float) -> float:
        """Apply conditional decay inhibition."""
        self.performance_metrics["inhibition_events"] += 1

        inhibition_factor = condition.get('inhibition_factor', 0.5)
        target_component = condition.get('target_component', 'global')

        # Calculate inhibited decay
        base_decay = system_state.get('base_decay_rate', 0.02)
        inhibited_decay = base_decay * (1.0 - inhibition_factor) * dt

        return inhibited_decay

    def analyze_decay_patterns(self, decay_history: List[Tuple[datetime, float]],
                             recovery_history: List[Tuple[datetime, float]],
                             time_window: int = 50) -> Dict[str, Any]:
        """
        Analyze decay and recovery patterns over time.

        Args:
            decay_history: Historical decay data
            recovery_history: Historical recovery data
            time_window: Analysis time window

        Returns:
            Pattern analysis results
        """
        self.performance_metrics["pattern_recognition"] += 1

        pattern_analysis = {
            'decay_pattern': 'stable',
            'recovery_pattern': 'stable',
            'decay_volatility': 0.0,
            'recovery_efficiency': 0.0,
            'net_trend': 'stable',
            'critical_periods': []
        }

        if len(decay_history) < 3:
            return pattern_analysis

        # Analyze decay patterns
        recent_decay = [decay for _, decay in decay_history[-time_window:]]
        pattern_analysis['decay_volatility'] = np.std(recent_decay) if recent_decay else 0.0

        if len(recent_decay) >= 5:
            decay_trend = np.polyfit(range(len(recent_decay)), recent_decay, 1)[0]
            if decay_trend > 0.001:
                pattern_analysis['decay_pattern'] = 'increasing'
            elif decay_trend < -0.001:
                pattern_analysis['decay_pattern'] = 'decreasing'

        # Analyze recovery patterns
        if recovery_history:
            recent_recovery = [recovery for _, recovery in recovery_history[-time_window:]]
            if recent_recovery:
                recovery_mean = np.mean(recent_recovery)
                decay_mean = np.mean(recent_decay) if recent_decay else 0.0
                pattern_analysis['recovery_efficiency'] = recovery_mean / (decay_mean + 0.001)

                if len(recent_recovery) >= 5:
                    recovery_trend = np.polyfit(range(len(recent_recovery)), recent_recovery, 1)[0]
                    if recovery_trend > 0.001:
                        pattern_analysis['recovery_pattern'] = 'improving'
                    elif recovery_trend < -0.001:
                        pattern_analysis['recovery_pattern'] = 'declining'

        # Determine net trend
        decay_trend_value = 0.001 if pattern_analysis['decay_pattern'] == 'increasing' else -0.001 if pattern_analysis['decay_pattern'] == 'decreasing' else 0.0
        recovery_trend_value = 0.001 if pattern_analysis['recovery_pattern'] == 'improving' else -0.001 if pattern_analysis['recovery_pattern'] == 'declining' else 0.0

        net_trend = decay_trend_value + recovery_trend_value
        if net_trend > 0.001:
            pattern_analysis['net_trend'] = 'deteriorating'
        elif net_trend < -0.001:
            pattern_analysis['net_trend'] = 'improving'

        # Identify critical periods (high decay, low recovery)
        if len(decay_history) >= 10:
            for i in range(10, len(decay_history)):
                decay_window = [d for _, d in decay_history[i-10:i]]
                decay_avg = np.mean(decay_window)

                recovery_avg = 0.0
                if i < len(recovery_history):
                    recovery_window = [r for _, r in recovery_history[max(0, i-10):i]]
                    if recovery_window:
                        recovery_avg = np.mean(recovery_window)

                if decay_avg > np.mean(recent_decay) * 1.5 and recovery_avg < pattern_analysis['recovery_efficiency'] * 0.5:
                    pattern_analysis['critical_periods'].append({
                        'start_index': i-10,
                        'end_index': i,
                        'decay_level': decay_avg,
                        'recovery_level': recovery_avg
                    })

        return pattern_analysis

    def optimize_decay_parameters(self, system_performance: Dict[str, Any],
                                pattern_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize decay parameters based on system performance and patterns.

        Args:
            system_performance: System performance metrics
            pattern_analysis: Pattern analysis results

        Returns:
            Optimization recommendations
        """
        optimization_results = {
            'parameter_adjustments': {},
            'expected_improvements': {},
            'risk_assessment': {},
            'implementation_priority': []
        }

        # Analyze current performance
        stability_score = system_performance.get('stability', 0.5)
        efficiency_score = system_performance.get('efficiency', 0.5)
        recovery_rate = system_performance.get('recovery_rate', 0.5)

        # Optimize based on pattern analysis
        decay_pattern = pattern_analysis.get('decay_pattern', 'stable')
        recovery_pattern = pattern_analysis.get('recovery_pattern', 'stable')

        if decay_pattern == 'increasing' and stability_score < 0.6:
            # Need to reduce decay rate
            optimization_results['parameter_adjustments']['decay_rate'] = 0.8  # 20% reduction
            optimization_results['expected_improvements']['stability'] = 0.15
            optimization_results['implementation_priority'].append('reduce_decay_rate')

        if recovery_pattern == 'declining' and efficiency_score < 0.6:
            # Need to improve recovery
            optimization_results['parameter_adjustments']['recovery_rate'] = 1.2  # 20% increase
            optimization_results['expected_improvements']['efficiency'] = 0.1
            optimization_results['implementation_priority'].append('enhance_recovery')

        if pattern_analysis.get('decay_volatility', 0.0) > 0.3:
            # High volatility - stabilize decay
            optimization_results['parameter_adjustments']['decay_stability'] = 1.3  # Increase stability
            optimization_results['expected_improvements']['predictability'] = 0.2
            optimization_results['implementation_priority'].append('stabilize_decay')

        # Risk assessment
        if decay_pattern == 'increasing':
            optimization_results['risk_assessment']['system_degradation'] = 0.8
        else:
            optimization_results['risk_assessment']['system_degradation'] = 0.2

        return optimization_results

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
