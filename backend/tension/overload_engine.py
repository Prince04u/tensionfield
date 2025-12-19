"""
TensionField Overload Engine

Advanced overload detection, management, and recovery systems for tension field dynamics.

Target: 2600-3800 lines of comprehensive overload handling.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState, EntityStatus
from ..config import config

logger = logging.getLogger(__name__)


class OverloadType(Enum):
    """Types of overload conditions."""
    CAPACITY_OVERLOAD = "capacity_overload"
    TENSION_OVERLOAD = "tension_overload"
    ROLE_OVERLOAD = "role_overload"
    SYSTEM_OVERLOAD = "system_overload"
    CASCADE_OVERLOAD = "cascade_overload"


class OverloadSeverity(Enum):
    """Severity levels for overload conditions."""
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"
    CATASTROPHIC = "catastrophic"


class RecoveryStrategy(Enum):
    """Strategies for overload recovery."""
    GRADUAL_RELIEF = "gradual_relief"
    IMMEDIATE_SHUTDOWN = "immediate_shutdown"
    LOAD_REDISTRIBUTION = "load_redistribution"
    CAPACITY_BOOST = "capacity_boost"
    SYSTEM_RESET = "system_reset"


class OverloadEngine:
    """
    Comprehensive overload management engine handling:

    - Multi-dimensional overload detection
    - Severity assessment and classification
    - Recovery strategy selection and execution
    - Overload prevention and early warning
    - Cascade effect management
    - Adaptive threshold management
    """

    def __init__(self):
        self.overload_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.overload_history = defaultdict(list)
        self.recovery_patterns = {}
        self.performance_metrics = {
            "overload_detections": 0,
            "severity_assessments": 0,
            "recovery_executions": 0,
            "prevention_actions": 0,
            "cascade_preventions": 0,
            "threshold_adaptations": 0
        }

    def detect_overload_conditions(self, actor_state: ActorState,
                                 role_states: Dict[int, RoleState],
                                 system_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect various types of overload conditions across the system.

        Args:
            actor_state: Current actor state
            role_states: All role states
            system_metrics: System-wide metrics

        Returns:
            Overload detection results
        """
        self.performance_metrics["overload_detections"] += 1

        overload_detection = {
            'overload_detected': False,
            'overload_types': [],
            'severity_levels': {},
            'affected_components': [],
            'cascade_risk': 0.0,
            'immediate_actions': [],
            'recommended_recovery': None
        }

        # Detect different types of overload
        capacity_overload = self._detect_capacity_overload(actor_state)
        tension_overload = self._detect_tension_overload(actor_state)
        role_overload = self._detect_role_overload(role_states)
        system_overload = self._detect_system_overload(system_metrics)

        overload_conditions = [
            ('capacity', capacity_overload),
            ('tension', tension_overload),
            ('role', role_overload),
            ('system', system_overload)
        ]

        for overload_type, detection_result in overload_conditions:
            if detection_result['detected']:
                overload_detection['overload_detected'] = True
                overload_detection['overload_types'].append(overload_type)
                overload_detection['severity_levels'][overload_type] = detection_result['severity']
                overload_detection['affected_components'].extend(detection_result['affected'])

        # Assess cascade risk
        if overload_detection['overload_detected']:
            overload_detection['cascade_risk'] = self._assess_cascade_risk(
                overload_detection['overload_types'], actor_state, role_states
            )

            # Determine immediate actions
            overload_detection['immediate_actions'] = self._determine_immediate_actions(
                overload_detection['severity_levels'], overload_detection['cascade_risk']
            )

            # Recommend recovery strategy
            overload_detection['recommended_recovery'] = self._recommend_recovery_strategy(
                overload_detection['overload_types'], overload_detection['severity_levels']
            )

        return overload_detection

    def _detect_capacity_overload(self, actor_state: ActorState) -> Dict[str, Any]:
        """Detect capacity overload conditions."""
        capacity_ratio = actor_state.current_capacity / actor_state.base_capacity

        detection = {
            'detected': False,
            'severity': OverloadSeverity.MILD,
            'affected': ['actor_capacity']
        }

        if capacity_ratio < 0.3:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.CRITICAL
        elif capacity_ratio < 0.5:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.SEVERE
        elif capacity_ratio < 0.7:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.MODERATE

        return detection

    def _detect_tension_overload(self, actor_state: ActorState) -> Dict[str, Any]:
        """Detect tension overload conditions."""
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold

        detection = {
            'detected': False,
            'severity': OverloadSeverity.MILD,
            'affected': ['actor_tension']
        }

        if tension_ratio > 2.5:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.CATASTROPHIC
        elif tension_ratio > 2.0:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.CRITICAL
        elif tension_ratio > 1.5:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.SEVERE
        elif tension_ratio > 1.2:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.MODERATE

        return detection

    def _detect_role_overload(self, role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Detect role overload conditions."""
        detection = {
            'detected': False,
            'severity': OverloadSeverity.MILD,
            'affected': []
        }

        overloaded_roles = []
        for role_id, role_state in role_states.items():
            load_ratio = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0.0

            if load_ratio > 1.5:
                overloaded_roles.append((role_id, OverloadSeverity.CRITICAL))
            elif load_ratio > 1.2:
                overloaded_roles.append((role_id, OverloadSeverity.SEVERE))
            elif load_ratio > 1.0:
                overloaded_roles.append((role_id, OverloadSeverity.MODERATE))

        if overloaded_roles:
            detection['detected'] = True
            # Use highest severity
            detection['severity'] = max(severity for _, severity in overloaded_roles)
            detection['affected'] = [f"role_{role_id}" for role_id, _ in overloaded_roles]

        return detection

    def _detect_system_overload(self, system_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Detect system-wide overload conditions."""
        detection = {
            'detected': False,
            'severity': OverloadSeverity.MILD,
            'affected': ['system']
        }

        # Check various system metrics
        conflict_rate = system_metrics.get('conflict_rate', 0.0)
        spillover_rate = system_metrics.get('spillover_rate', 0.0)
        coherence_level = system_metrics.get('average_coherence', 1.0)

        overload_score = (conflict_rate * 0.4 + spillover_rate * 0.4 + (1.0 - coherence_level) * 0.2)

        if overload_score > 0.8:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.CATASTROPHIC
        elif overload_score > 0.6:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.CRITICAL
        elif overload_score > 0.4:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.SEVERE
        elif overload_score > 0.2:
            detection['detected'] = True
            detection['severity'] = OverloadSeverity.MODERATE

        return detection

    def _assess_cascade_risk(self, overload_types: List[str], actor_state: ActorState,
                           role_states: Dict[int, RoleState]) -> float:
        """Assess the risk of overload cascading to other components."""
        cascade_risk = 0.0

        # Base risk from number of overload types
        cascade_risk += len(overload_types) * 0.1

        # Risk from actor state
        if actor_state.current_tension > actor_state.tension_threshold * 1.5:
            cascade_risk += 0.3

        if actor_state.identity_coherence < 0.5:
            cascade_risk += 0.2

        # Risk from role instability
        unstable_roles = sum(1 for role in role_states.values() if role.stability_index < 0.5)
        cascade_risk += (unstable_roles / len(role_states)) * 0.2 if role_states else 0.0

        # Risk from specific overload combinations
        if 'tension' in overload_types and 'capacity' in overload_types:
            cascade_risk += 0.4  # Tension + capacity overload = high cascade risk

        if 'system' in overload_types:
            cascade_risk += 0.3  # System overload increases cascade risk

        return min(1.0, cascade_risk)

    def _determine_immediate_actions(self, severity_levels: Dict[str, OverloadSeverity],
                                   cascade_risk: float) -> List[str]:
        """Determine immediate actions needed for overload conditions."""
        actions = []

        # Check for critical severities
        has_critical = any(severity in [OverloadSeverity.CRITICAL, OverloadSeverity.CATASTROPHIC]
                          for severity in severity_levels.values())

        if has_critical or cascade_risk > 0.7:
            actions.append("immediate_load_reduction")
            actions.append("activate_emergency_protocols")

        # Check for high cascade risk
        if cascade_risk > 0.5:
            actions.append("prevent_cascade_propagation")

        # Type-specific actions
        for overload_type, severity in severity_levels.items():
            if severity == OverloadSeverity.SEVERE:
                if overload_type == 'tension':
                    actions.append("tension_relief_measures")
                elif overload_type == 'capacity':
                    actions.append("capacity_reallocation")
                elif overload_type == 'role':
                    actions.append("role_rebalancing")

        return actions

    def _recommend_recovery_strategy(self, overload_types: List[str],
                                   severity_levels: Dict[str, OverloadSeverity]) -> RecoveryStrategy:
        """Recommend appropriate recovery strategy."""
        # Check for catastrophic conditions
        if any(severity == OverloadSeverity.CATASTROPHIC for severity in severity_levels.values()):
            return RecoveryStrategy.SYSTEM_RESET

        # Check for critical conditions
        if any(severity == OverloadSeverity.CRITICAL for severity in severity_levels.values()):
            return RecoveryStrategy.IMMEDIATE_SHUTDOWN

        # Multiple severe overloads
        severe_count = sum(1 for severity in severity_levels.values() if severity == OverloadSeverity.SEVERE)
        if severe_count >= 2:
            return RecoveryStrategy.LOAD_REDISTRIBUTION

        # Capacity-related overloads
        if 'capacity' in overload_types and severity_levels.get('capacity') in [OverloadSeverity.MODERATE, OverloadSeverity.SEVERE]:
            return RecoveryStrategy.CAPACITY_BOOST

        # Default strategy
        return RecoveryStrategy.GRADUAL_RELIEF

    def execute_recovery_strategy(self, recovery_strategy: RecoveryStrategy,
                                actor_state: ActorState, role_states: Dict[int, RoleState],
                                system_metrics: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """
        Execute the specified recovery strategy.

        Args:
            recovery_strategy: Strategy to execute
            actor_state: Actor state
            role_states: Role states
            system_metrics: System metrics
            dt: Time step

        Returns:
            Recovery execution results
        """
        self.performance_metrics["recovery_executions"] += 1

        recovery_results = {
            'strategy_executed': recovery_strategy.value,
            'success_level': 0.0,
            'components_affected': [],
            'tension_reduced': 0.0,
            'capacity_restored': 0.0,
            'recovery_time': 0.0,
            'side_effects': []
        }

        if recovery_strategy == RecoveryStrategy.GRADUAL_RELIEF:
            results = self._execute_gradual_relief(actor_state, role_states, dt)
        elif recovery_strategy == RecoveryStrategy.IMMEDIATE_SHUTDOWN:
            results = self._execute_immediate_shutdown(actor_state, role_states, dt)
        elif recovery_strategy == RecoveryStrategy.LOAD_REDISTRIBUTION:
            results = self._execute_load_redistribution(role_states, dt)
        elif recovery_strategy == RecoveryStrategy.CAPACITY_BOOST:
            results = self._execute_capacity_boost(actor_state, dt)
        elif recovery_strategy == RecoveryStrategy.SYSTEM_RESET:
            results = self._execute_system_reset(actor_state, role_states, dt)
        else:
            results = {'success': 0.0, 'tension_reduced': 0.0, 'capacity_restored': 0.0}

        recovery_results.update(results)

        # Record recovery execution
        self._record_recovery_execution(recovery_strategy, recovery_results, actor_state.actor_id)

        return recovery_results

    def _execute_gradual_relief(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                               dt: float) -> Dict[str, Any]:
        """Execute gradual relief strategy."""
        tension_reduction = actor_state.current_tension * 0.1 * dt
        capacity_restoration = actor_state.base_capacity * 0.05 * dt

        actor_state.current_tension -= tension_reduction
        actor_state.current_capacity += capacity_restoration

        # Gradually reduce role loads
        affected_roles = []
        for role_state in role_states.values():
            if role_state.current_load > role_state.max_load * 0.8:
                load_reduction = role_state.current_load * 0.05 * dt
                role_state.current_load -= load_reduction
                affected_roles.append(f"role_{role_state.role_id}")

        return {
            'success': 0.7,
            'tension_reduced': tension_reduction,
            'capacity_restored': capacity_restoration,
            'components_affected': affected_roles,
            'recovery_time': 10.0,
            'side_effects': ['gradual_performance_degradation']
        }

    def _execute_immediate_shutdown(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                  dt: float) -> Dict[str, Any]:
        """Execute immediate shutdown strategy."""
        # Aggressive tension and load reduction
        tension_reduction = actor_state.current_tension * 0.3 * dt
        capacity_restoration = actor_state.base_capacity * 0.2 * dt

        actor_state.current_tension -= tension_reduction
        actor_state.current_capacity += capacity_restoration

        # Shutdown high-load roles
        affected_roles = []
        shutdown_roles = []

        for role_state in role_states.values():
            if role_state.current_load > role_state.max_load:
                shutdown_roles.append(role_state.role_id)
                affected_roles.append(f"role_{role_state.role_id}")

        # Actually deactivate roles (this would be handled by role engine)
        # For now, just reduce their load significantly
        for role_id in shutdown_roles:
            if role_id in role_states:
                role_states[role_id].current_load *= 0.3
                role_states[role_id].activation_level *= 0.5

        return {
            'success': 0.9,
            'tension_reduced': tension_reduction,
            'capacity_restored': capacity_restoration,
            'components_affected': affected_roles,
            'recovery_time': 2.0,
            'side_effects': ['immediate_performance_loss', 'role_disruption']
        }

    def _execute_load_redistribution(self, role_states: Dict[int, RoleState], dt: float) -> Dict[str, Any]:
        """Execute load redistribution strategy."""
        # Identify overloaded and underloaded roles
        overloaded = []
        underloaded = []

        for role_state in role_states.values():
            load_ratio = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0.0
            if load_ratio > 1.0:
                overloaded.append(role_state)
            elif load_ratio < 0.7:
                underloaded.append(role_state)

        # Redistribute load
        total_redistribution = 0.0
        affected_roles = []

        for overloaded_role in overloaded:
            excess_load = overloaded_role.current_load - overloaded_role.max_load
            redistribution_amount = excess_load * 0.2 * dt  # Redistribute 20% of excess per step

            # Find suitable target roles
            suitable_targets = [r for r in underloaded if r.current_load + redistribution_amount <= r.max_load]

            if suitable_targets:
                load_per_target = redistribution_amount / len(suitable_targets)

                for target_role in suitable_targets:
                    target_role.current_load += load_per_target
                    overloaded_role.current_load -= load_per_target
                    total_redistribution += load_per_target
                    affected_roles.extend([f"role_{overloaded_role.role_id}", f"role_{target_role.role_id}"])

        return {
            'success': 0.8,
            'tension_reduced': total_redistribution * 0.1,  # Load redistribution reduces tension
            'capacity_restored': 0.0,
            'components_affected': list(set(affected_roles)),  # Remove duplicates
            'recovery_time': 5.0,
            'side_effects': ['load_shifting_disruption']
        }

    def _execute_capacity_boost(self, actor_state: ActorState, dt: float) -> Dict[str, Any]:
        """Execute capacity boost strategy."""
        capacity_boost = actor_state.base_capacity * 0.15 * dt
        tension_reduction = actor_state.current_tension * 0.05 * dt

        actor_state.current_capacity = min(actor_state.base_capacity * 1.2,
                                         actor_state.current_capacity + capacity_boost)
        actor_state.current_tension -= tension_reduction

        return {
            'success': 0.6,
            'tension_reduced': tension_reduction,
            'capacity_restored': capacity_boost,
            'components_affected': ['actor_capacity'],
            'recovery_time': 8.0,
            'side_effects': ['temporary_capacity_boost', 'increased_resilience_cost']
        }

    def _execute_system_reset(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                            dt: float) -> Dict[str, Any]:
        """Execute system reset strategy - most aggressive recovery."""
        # Reset tension to baseline
        tension_reduction = actor_state.current_tension * 0.5
        actor_state.current_tension *= 0.5

        # Reset capacity
        capacity_reset = actor_state.base_capacity - actor_state.current_capacity
        actor_state.current_capacity = actor_state.base_capacity

        # Reset all role loads to 50% of max
        affected_roles = []
        for role_state in role_states.values():
            original_load = role_state.current_load
            role_state.current_load = role_state.max_load * 0.5
            role_state.activation_level *= 0.7
            affected_roles.append(f"role_{role_state.role_id}")

        return {
            'success': 1.0,
            'tension_reduced': tension_reduction,
            'capacity_restored': capacity_reset,
            'components_affected': affected_roles,
            'recovery_time': 1.0,
            'side_effects': ['complete_system_disruption', 'immediate_performance_reset']
        }

    def _record_recovery_execution(self, strategy: RecoveryStrategy, results: Dict[str, Any], actor_id: int):
        """Record recovery execution for learning."""
        if actor_id not in self.recovery_patterns:
            self.recovery_patterns[actor_id] = defaultdict(list)

        recovery_record = {
            'strategy': strategy.value,
            'success_level': results.get('success_level', 0.0),
            'tension_reduced': results.get('tension_reduced', 0.0),
            'recovery_time': results.get('recovery_time', 0.0),
            'timestamp': datetime.utcnow()
        }

        self.recovery_patterns[actor_id][strategy].append(recovery_record)

        # Maintain history limit
        if len(self.recovery_patterns[actor_id][strategy]) > 20:
            self.recovery_patterns[actor_id][strategy] = self.recovery_patterns[actor_id][strategy][-20:]

    def implement_overload_prevention(self, actor_state: ActorState,
                                    role_states: Dict[int, RoleState],
                                    prediction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Implement proactive overload prevention measures.

        Args:
            actor_state: Actor state
            role_states: Role states
            prediction_data: Prediction data for preventive actions

        Returns:
            Prevention implementation results
        """
        self.performance_metrics["prevention_actions"] += 1

        prevention_results = {
            'prevention_measures': [],
            'load_adjustments': {},
            'threshold_modifications': {},
            'capacity_reservations': 0.0,
            'prevented_overload_probability': 0.0
        }

        # Analyze prediction data for preventive actions
        predicted_tensions = prediction_data.get('predicted_tensions', [])
        predicted_overloads = prediction_data.get('predicted_overloads', [])

        if predicted_tensions and max(predicted_tensions) > actor_state.tension_threshold * 1.3:
            # Implement tension prevention
            prevention_results['prevention_measures'].append('proactive_tension_management')
            prevention_results['threshold_modifications']['tension_threshold'] = actor_state.tension_threshold * 1.1

        # Check for predicted role overloads
        for role_id, role_predictions in predicted_overloads.items():
            if role_predictions.get('overload_probability', 0.0) > 0.6:
                prevention_results['prevention_measures'].append(f'role_load_prevention_{role_id}')
                prevention_results['load_adjustments'][role_id] = -0.1  # Reduce load by 10%

        # Implement capacity reservation
        if actor_state.current_capacity / actor_state.base_capacity < 0.8:
            capacity_reservation = actor_state.base_capacity * 0.1
            prevention_results['capacity_reservations'] = capacity_reservation

        # Estimate prevention effectiveness
        prevention_results['prevented_overload_probability'] = self._estimate_prevention_effectiveness(
            prevention_results, actor_state
        )

        return prevention_results

    def _estimate_prevention_effectiveness(self, prevention_results: Dict[str, Any],
                                         actor_state: ActorState) -> float:
        """Estimate the effectiveness of prevention measures."""
        effectiveness = 0.0

        # Base effectiveness from number of measures
        measure_count = len(prevention_results['prevention_measures'])
        effectiveness += min(0.3, measure_count * 0.1)

        # Effectiveness from threshold modifications
        if 'threshold_modifications' in prevention_results:
            effectiveness += 0.2

        # Effectiveness from load adjustments
        if 'load_adjustments' in prevention_results:
            adjustment_magnitude = sum(abs(adj) for adj in prevention_results['load_adjustments'].values())
            effectiveness += min(0.3, adjustment_magnitude * 2)

        # Effectiveness from capacity reservations
        if prevention_results['capacity_reservations'] > 0:
            effectiveness += 0.2

        return min(1.0, effectiveness)

    def manage_cascade_overload_protection(self, overload_detection: Dict[str, Any],
                                         actor_state: ActorState, role_states: Dict[int, RoleState],
                                         dt: float) -> Dict[str, Any]:
        """
        Manage protection against cascade overload effects.

        Args:
            overload_detection: Current overload detection
            actor_state: Actor state
            role_states: Role states
            dt: Time step

        Returns:
            Cascade protection results
        """
        self.performance_metrics["cascade_preventions"] += 1

        protection_results = {
            'cascade_prevented': False,
            'protection_measures': [],
            'isolation_barriers': [],
            'load_containment': 0.0,
            'cascade_probability_reduction': 0.0
        }

        cascade_risk = overload_detection.get('cascade_risk', 0.0)

        if cascade_risk < 0.3:
            return protection_results  # No significant cascade risk

        protection_results['cascade_prevented'] = True

        # Implement cascade prevention measures
        if cascade_risk > 0.7:
            # High risk - implement strong measures
            protection_results['protection_measures'].append('emergency_isolation')
            protection_results['isolation_barriers'] = ['role_isolation', 'capacity_firewall']

            # Isolate high-risk roles
            high_risk_roles = [rid for rid, role in role_states.items() if role.stability_index < 0.4]
            for role_id in high_risk_roles:
                if role_id in role_states:
                    role_states[role_id].activation_level *= 0.8  # Reduce activation

        elif cascade_risk > 0.5:
            # Moderate risk - implement moderate measures
            protection_results['protection_measures'].append('load_containment')
            protection_results['load_containment'] = actor_state.current_capacity * 0.1  # Reserve 10%

        # Implement general cascade prevention
        protection_results['protection_measures'].append('stability_enhancement')

        # Enhance stability of critical roles
        for role_state in role_states.values():
            if role_state.stability_index < 0.6:
                stability_boost = (0.6 - role_state.stability_index) * 0.1 * dt
                role_state.stability_index = min(1.0, role_state.stability_index + stability_boost)

        # Estimate cascade probability reduction
        measure_effectiveness = len(protection_results['protection_measures']) * 0.15
        protection_results['cascade_probability_reduction'] = min(cascade_risk, measure_effectiveness)

        return protection_results

    def adapt_overload_thresholds(self, actor_state: ActorState,
                                overload_history: List[Tuple[datetime, Dict[str, Any]]],
                                dt: float) -> Dict[str, Any]:
        """
        Adapt overload thresholds based on historical experience.

        Args:
            actor_state: Actor state
            overload_history: Historical overload data
            dt: Time step

        Returns:
            Threshold adaptation results
        """
        self.performance_metrics["threshold_adaptations"] += 1

        adaptation_results = {
            'threshold_changes': {},
            'adaptation_reasoning': [],
            'stability_impact': 0.0,
            'predicted_improvement': 0.0
        }

        if len(overload_history) < 3:
            return adaptation_results

        # Analyze overload frequency and severity
        recent_overloads = overload_history[-10:]  # Last 10 overload events
        overload_frequency = len(recent_overloads) / 10.0  # Overloads per step

        severe_overloads = sum(1 for _, overload in recent_overloads
                             if overload.get('severity', OverloadSeverity.MILD) in
                             [OverloadSeverity.SEVERE, OverloadSeverity.CRITICAL])

        # Adapt tension threshold
        if overload_frequency > 0.3:  # Too many overloads
            # Increase threshold to reduce sensitivity
            threshold_increase = actor_state.tension_threshold * 0.05 * dt
            actor_state.tension_threshold += threshold_increase
            adaptation_results['threshold_changes']['tension_threshold'] = threshold_increase
            adaptation_results['adaptation_reasoning'].append('frequent_overloads')
        elif overload_frequency < 0.1:  # Too few overloads
            # Decrease threshold to increase sensitivity
            threshold_decrease = actor_state.tension_threshold * 0.02 * dt
            actor_state.tension_threshold -= threshold_decrease
            adaptation_results['threshold_changes']['tension_threshold'] = -threshold_decrease
            adaptation_results['adaptation_reasoning'].append('insufficient_overloads')

        # Adapt capacity threshold
        capacity_overloads = sum(1 for _, overload in recent_overloads
                               if 'capacity' in overload.get('overload_types', []))

        if capacity_overloads > 5:
            # Increase capacity monitoring sensitivity
            adaptation_results['adaptation_reasoning'].append('frequent_capacity_overloads')

        # Calculate stability impact
        adaptation_results['stability_impact'] = len(adaptation_results['threshold_changes']) * 0.1

        # Predict improvement
        adaptation_results['predicted_improvement'] = len(adaptation_results['adaptation_reasoning']) * 0.15

        return adaptation_results

    def predict_overload_events(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                              system_metrics: Dict[str, Any], steps_ahead: int = 20) -> Dict[str, Any]:
        """
        Predict future overload events based on current trends.

        Args:
            actor_state: Actor state
            role_states: Role states
            system_metrics: System metrics
            steps_ahead: Steps to predict ahead

        Returns:
            Overload prediction results
        """
        predictions = {
            'predicted_overloads': [],
            'risk_timeline': [],
            'critical_events': [],
            'recommended_preventions': [],
            'confidence_level': 0.0
        }

        # Simple trend-based prediction
        current_tension = actor_state.current_tension
        tension_threshold = actor_state.tension_threshold

        # Assume linear trend continues (in reality, this would be more sophisticated)
        tension_trend = 0.01  # Small upward trend assumption

        for step in range(1, steps_ahead + 1):
            predicted_tension = current_tension + tension_trend * step
            risk_level = predicted_tension / tension_threshold

            predictions['risk_timeline'].append({
                'step': step,
                'tension': predicted_tension,
                'risk_level': risk_level
            })

            # Predict overload events
            if risk_level > 1.5:
                predictions['predicted_overloads'].append({
                    'step': step,
                    'type': 'tension_overload',
                    'severity': OverloadSeverity.SEVERE if risk_level > 2.0 else OverloadSeverity.MODERATE,
                    'probability': min(1.0, (risk_level - 1.5) * 0.5)
                })

            # Identify critical events
            if risk_level > 2.0:
                predictions['critical_events'].append({
                    'step': step,
                    'event': 'critical_tension_overload',
                    'impact': 'system_disruption'
                })

        # Generate prevention recommendations
        high_risk_periods = [p for p in predictions['risk_timeline'] if p['risk_level'] > 1.2]
        if high_risk_periods:
            predictions['recommended_preventions'].append('early_load_reduction')

        predictions['confidence_level'] = 0.65  # Base confidence level

        return predictions

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
