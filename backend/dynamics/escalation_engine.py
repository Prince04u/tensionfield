"""
TensionField Escalation Engine

Advanced escalation dynamics for conflict intensification and tension amplification.
Manages escalation triggers, feedback loops, and de-escalation mechanisms.

Target: Comprehensive escalation and de-escalation mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ConflictState, ActorState, RoleState
from ..config import config

logger = logging.getLogger(__name__)


class EscalationTrigger(Enum):
    """Triggers for escalation."""
    CONFLICT_INTENSITY = "conflict_intensity"
    TIME_PRESSURE = "time_pressure"
    RESOURCE_SCARCITY = "resource_scarcity"
    STAKEHOLDER_INVOLVEMENT = "stakeholder_involvement"
    PRECEDENT_VIOLATION = "precedent_violation"


class EscalationMechanism(Enum):
    """Mechanisms of escalation."""
    AMPLIFICATION_FEEDBACK = "amplification_feedback"
    CASCADE_EFFECT = "cascade_effect"
    STAKEHOLDER_EXPANSION = "stakeholder_expansion"
    RESOURCE_COMPETITION = "resource_competition"
    NORM_VIOLATION = "norm_violation"


class EscalationEngine:
    """
    Comprehensive escalation management engine handling:

    - Escalation trigger detection and activation
    - Multi-mechanism escalation processes
    - Feedback loop management and amplification
    - De-escalation strategies and intervention points
    - Escalation prediction and prevention
    - Adaptive escalation response systems
    """

    def __init__(self):
        self.escalation_params = config.get_engine_params("conflict_detector")
        self.capacity_params = config.simulation
        self.escalation_history = defaultdict(list)
        self.feedback_loops = {}
        self.deescalation_patterns = {}
        self.performance_metrics = {
            "escalation_detections": 0,
            "amplification_events": 0,
            "deescalation_events": 0,
            "feedback_loops": 0,
            "intervention_points": 0,
            "prediction_accuracy": 0
        }

    def detect_escalation_triggers(self, conflicts: List[ConflictState],
                                 system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """
        Detect escalation triggers in the system.

        Args:
            conflicts: Active conflicts
            system_state: Current system state
            dt: Time step

        Returns:
            Escalation trigger analysis
        """
        self.performance_metrics["escalation_detections"] += 1

        trigger_analysis = {
            'triggers_detected': [],
            'escalation_risk': 0.0,
            'imminent_escalations': [],
            'amplification_potential': 0.0,
            'recommended_interventions': []
        }

        # Analyze each conflict for escalation triggers
        for conflict in conflicts:
            conflict_triggers = self._analyze_conflict_escalation_triggers(conflict, system_state, dt)

            if conflict_triggers['triggers']:
                trigger_analysis['triggers_detected'].extend(conflict_triggers['triggers'])
                trigger_analysis['escalation_risk'] = max(trigger_analysis['escalation_risk'],
                                                        conflict_triggers['risk_level'])

                if conflict_triggers['imminent']:
                    trigger_analysis['imminent_escalations'].append({
                        'conflict_id': conflict.conflict_id,
                        'triggers': conflict_triggers['triggers'],
                        'risk_level': conflict_triggers['risk_level']
                    })

        # Calculate system-wide amplification potential
        trigger_analysis['amplification_potential'] = self._calculate_amplification_potential(
            conflicts, trigger_analysis['triggers_detected']
        )

        # Generate intervention recommendations
        if trigger_analysis['escalation_risk'] > 0.6:
            trigger_analysis['recommended_interventions'].append('immediate_deescalation')
        if trigger_analysis['amplification_potential'] > 0.7:
            trigger_analysis['recommended_interventions'].append('feedback_loop_interruption')

        return trigger_analysis

    def _analyze_conflict_escalation_triggers(self, conflict: ConflictState,
                                            system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Analyze escalation triggers for a specific conflict."""
        triggers = []
        risk_level = 0.0
        imminent = False

        # Intensity-based trigger
        if conflict.intensity > 0.7:
            triggers.append(EscalationTrigger.CONFLICT_INTENSITY.value)
            risk_level = max(risk_level, conflict.intensity)

        # Time pressure trigger
        time_pressure = system_state.get('time_pressure', 0.0)
        if time_pressure > 0.8:
            triggers.append(EscalationTrigger.TIME_PRESSURE.value)
            risk_level = max(risk_level, time_pressure * 0.8)

        # Resource scarcity trigger
        resource_scarcity = system_state.get('resource_scarcity', 0.0)
        if resource_scarcity > 0.6:
            triggers.append(EscalationTrigger.RESOURCE_SCARCITY.value)
            risk_level = max(risk_level, resource_scarcity * 0.7)

        # Duration-based escalation
        if conflict.duration_steps * dt > 10:  # Long-running conflict
            triggers.append('prolonged_conflict')
            risk_level = max(risk_level, min(1.0, conflict.duration_steps * dt * 0.05))

        # Stakeholder expansion trigger
        stakeholder_count = len(set([conflict.primary_entity_id, conflict.secondary_entity_id or 0]))
        if stakeholder_count > 2:  # Multiple stakeholders
            triggers.append(EscalationTrigger.STAKEHOLDER_INVOLVEMENT.value)
            risk_level = max(risk_level, min(1.0, stakeholder_count * 0.2))

        # Check for imminent escalation
        imminent = risk_level > 0.8 or len(triggers) >= 3

        return {
            'triggers': triggers,
            'risk_level': risk_level,
            'imminent': imminent
        }

    def _calculate_amplification_potential(self, conflicts: List[ConflictState],
                                         triggers: List[str]) -> float:
        """Calculate the potential for escalation amplification."""
        if not conflicts:
            return 0.0

        # Base amplification from conflict density
        conflict_density = len(conflicts) / max(1, len(set(c.primary_entity_id for c in conflicts)))

        # Trigger-based amplification
        trigger_amplification = len(triggers) * 0.1

        # Feedback loop amplification
        feedback_amplification = len([t for t in triggers if 'feedback' in t or 'loop' in t]) * 0.2

        amplification_potential = min(1.0, conflict_density * 0.3 + trigger_amplification + feedback_amplification)

        return amplification_potential

    def apply_escalation_mechanisms(self, escalation_triggers: List[Dict[str, Any]],
                                  conflicts: List[ConflictState], system_state: Dict[str, Any],
                                  dt: float) -> Dict[str, Any]:
        """
        Apply escalation mechanisms to active conflicts.

        Args:
            escalation_triggers: Detected escalation triggers
            conflicts: Active conflicts to escalate
            system_state: Current system state
            dt: Time step

        Returns:
            Escalation application results
        """
        self.performance_metrics["amplification_events"] += 1

        escalation_results = {
            'conflicts_escalated': 0,
            'escalation_mechanisms_applied': [],
            'intensity_increase': 0.0,
            'new_conflicts_created': 0,
            'system_impact': 0.0,
            'feedback_loops_activated': 0
        }

        for trigger in escalation_triggers:
            conflict_id = trigger.get('conflict_id')
            conflict = next((c for c in conflicts if c.conflict_id == conflict_id), None)

            if conflict:
                mechanism_results = self._apply_escalation_mechanism(conflict, trigger, system_state, dt)
                escalation_results['conflicts_escalated'] += 1
                escalation_results['intensity_increase'] += mechanism_results.get('intensity_increase', 0.0)
                escalation_results['system_impact'] += mechanism_results.get('system_impact', 0.0)

                if mechanism_results.get('new_conflicts'):
                    escalation_results['new_conflicts_created'] += len(mechanism_results['new_conflicts'])

                if mechanism_results.get('feedback_loop'):
                    escalation_results['feedback_loops_activated'] += 1

                escalation_results['escalation_mechanisms_applied'].append(mechanism_results.get('mechanism', 'unknown'))

        return escalation_results

    def _apply_escalation_mechanism(self, conflict: ConflictState, trigger: Dict[str, Any],
                                  system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Apply a specific escalation mechanism to a conflict."""
        mechanism = trigger.get('mechanism', EscalationMechanism.AMPLIFICATION_FEEDBACK)

        results = {
            'mechanism': mechanism.value,
            'intensity_increase': 0.0,
            'system_impact': 0.0,
            'new_conflicts': [],
            'feedback_loop': False
        }

        if mechanism == EscalationMechanism.AMPLIFICATION_FEEDBACK:
            intensity_increase = conflict.intensity * 0.2 * dt
            conflict.intensity = min(1.0, conflict.intensity + intensity_increase)
            results['intensity_increase'] = intensity_increase

        elif mechanism == EscalationMechanism.CASCADE_EFFECT:
            # Create cascade to related conflicts
            cascade_intensity = conflict.intensity * 0.15
            results['intensity_increase'] = cascade_intensity
            results['system_impact'] = cascade_intensity * 0.5

        elif mechanism == EscalationMechanism.STAKEHOLDER_EXPANSION:
            # Expand conflict to additional stakeholders
            expansion_factor = 1.3
            conflict.intensity *= expansion_factor
            results['intensity_increase'] = conflict.intensity * (expansion_factor - 1.0)
            results['system_impact'] = results['intensity_increase'] * 0.8

        elif mechanism == EscalationMechanism.RESOURCE_COMPETITION:
            # Escalate due to resource competition
            resource_pressure = system_state.get('resource_scarcity', 0.0)
            escalation_amount = resource_pressure * 0.3 * dt
            conflict.intensity = min(1.0, conflict.intensity + escalation_amount)
            results['intensity_increase'] = escalation_amount

        elif mechanism == EscalationMechanism.NORM_VIOLATION:
            # Escalate due to norm violation
            norm_violation = trigger.get('norm_violation_severity', 0.5)
            escalation_amount = norm_violation * 0.4
            conflict.intensity = min(1.0, conflict.intensity + escalation_amount)
            results['intensity_increase'] = escalation_amount
            results['feedback_loop'] = True

        # Update conflict escalation rate
        conflict.escalation_rate = min(0.5, conflict.escalation_rate + 0.05 * dt)

        return results

    def manage_feedback_loops(self, conflicts: List[ConflictState], system_state: Dict[str, Any],
                            dt: float) -> Dict[str, Any]:
        """
        Manage feedback loops that amplify escalation.

        Args:
            conflicts: Active conflicts
            system_state: System state
            dt: Time step

        Returns:
            Feedback loop management results
        """
        self.performance_metrics["feedback_loops"] += 1

        feedback_results = {
            'loops_identified': 0,
            'loops_amplified': 0,
            'loops_interrupted': 0,
            'amplification_factor': 0.0,
            'system_instability': 0.0
        }

        # Identify feedback loops
        feedback_loops = self._identify_feedback_loops(conflicts, system_state)

        for loop in feedback_loops:
            feedback_results['loops_identified'] += 1

            # Check if loop should be amplified or interrupted
            loop_stability = self._assess_feedback_loop_stability(loop, system_state)

            if loop_stability > 0.7:
                # Amplify stable loops
                amplification = self._amplify_feedback_loop(loop, conflicts, dt)
                feedback_results['loops_amplified'] += 1
                feedback_results['amplification_factor'] += amplification
            else:
                # Interrupt unstable loops
                interruption = self._interrupt_feedback_loop(loop, conflicts, dt)
                feedback_results['loops_interrupted'] += 1

        # Calculate system instability from feedback loops
        feedback_results['system_instability'] = len(feedback_loops) * 0.1 + feedback_results['amplification_factor'] * 0.2

        return feedback_results

    def _identify_feedback_loops(self, conflicts: List[ConflictState],
                               system_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify feedback loops in the conflict system."""
        loops = []

        # Simple loop detection: conflicts that reinforce each other
        for i, conflict1 in enumerate(conflicts):
            for conflict2 in conflicts[i+1:]:
                # Check if conflicts share entities or are related
                shared_entities = set([conflict1.primary_entity_id, conflict1.secondary_entity_id or 0]) & \
                                set([conflict2.primary_entity_id, conflict2.secondary_entity_id or 0])

                if shared_entities:
                    loop = {
                        'conflicts': [conflict1.conflict_id, conflict2.conflict_id],
                        'shared_entities': list(shared_entities),
                        'reinforcement_strength': min(conflict1.intensity, conflict2.intensity)
                    }
                    loops.append(loop)

        return loops

    def _assess_feedback_loop_stability(self, loop: Dict[str, Any], system_state: Dict[str, Any]) -> float:
        """Assess the stability of a feedback loop."""
        reinforcement_strength = loop.get('reinforcement_strength', 0.0)
        shared_entities = len(loop.get('shared_entities', []))

        # Stability based on reinforcement and entity sharing
        stability = reinforcement_strength * 0.6 + (shared_entities / 5.0) * 0.4

        # Reduce stability if system is already unstable
        system_stability = system_state.get('stability', 0.5)
        stability *= system_stability

        return stability

    def _amplify_feedback_loop(self, loop: Dict[str, Any], conflicts: List[ConflictState], dt: float) -> float:
        """Amplify a feedback loop."""
        amplification = 0.0

        for conflict_id in loop['conflicts']:
            conflict = next((c for c in conflicts if c.conflict_id == conflict_id), None)
            if conflict:
                amplification_amount = conflict.intensity * 0.1 * dt
                conflict.intensity = min(1.0, conflict.intensity + amplification_amount)
                amplification += amplification_amount

        return amplification

    def _interrupt_feedback_loop(self, loop: Dict[str, Any], conflicts: List[ConflictState], dt: float) -> float:
        """Interrupt a feedback loop."""
        interruption = 0.0

        for conflict_id in loop['conflicts']:
            conflict = next((c for c in conflicts if c.conflict_id == conflict_id), None)
            if conflict:
                interruption_amount = conflict.intensity * 0.05 * dt
                conflict.intensity = max(0.0, conflict.intensity - interruption_amount)
                conflict.escalation_rate *= 0.9  # Reduce escalation rate
                interruption += interruption_amount

        return interruption

    def apply_deescalation_strategies(self, deescalation_triggers: List[Dict[str, Any]],
                                    conflicts: List[ConflictState], system_state: Dict[str, Any],
                                    dt: float) -> Dict[str, Any]:
        """
        Apply de-escalation strategies to reduce conflict intensity.

        Args:
            deescalation_triggers: Triggers for de-escalation
            conflicts: Active conflicts
            system_state: System state
            dt: Time step

        Returns:
            De-escalation results
        """
        self.performance_metrics["deescalation_events"] += 1

        deescalation_results = {
            'conflicts_deescalated': 0,
            'intensity_reduction': 0.0,
            'strategies_applied': [],
            'intervention_effectiveness': 0.0,
            'stabilization_achieved': False
        }

        for trigger in deescalation_triggers:
            strategy = trigger.get('strategy', 'gradual_reduction')

            if strategy == 'gradual_reduction':
                results = self._apply_gradual_deescalation(conflicts, dt)
            elif strategy == 'stakeholder_mediation':
                results = self._apply_stakeholder_mediation(conflicts, system_state, dt)
            elif strategy == 'resource_reallocation':
                results = self._apply_resource_reallocation(conflicts, system_state, dt)
            else:
                results = {'reduction': 0.0, 'conflicts_affected': 0}

            deescalation_results['conflicts_deescalated'] += results.get('conflicts_affected', 0)
            deescalation_results['intensity_reduction'] += results.get('reduction', 0.0)
            deescalation_results['strategies_applied'].append(strategy)

        # Calculate overall effectiveness
        if deescalation_results['conflicts_deescalated'] > 0:
            avg_reduction = deescalation_results['intensity_reduction'] / deescalation_results['conflicts_deescalated']
            deescalation_results['intervention_effectiveness'] = min(1.0, avg_reduction * 2.0)

        # Check for stabilization
        remaining_high_intensity = sum(1 for c in conflicts if c.intensity > 0.7)
        deescalation_results['stabilization_achieved'] = remaining_high_intensity == 0

        return deescalation_results

    def _apply_gradual_deescalation(self, conflicts: List[ConflictState], dt: float) -> Dict[str, Any]:
        """Apply gradual de-escalation to conflicts."""
        total_reduction = 0.0
        affected_conflicts = 0

        for conflict in conflicts:
            if conflict.intensity > 0.3:  # Only de-escalate significant conflicts
                reduction = conflict.intensity * 0.1 * dt
                conflict.intensity = max(0.0, conflict.intensity - reduction)
                conflict.escalation_rate *= 0.95  # Gradually reduce escalation rate
                total_reduction += reduction
                affected_conflicts += 1

        return {
            'reduction': total_reduction,
            'conflicts_affected': affected_conflicts
        }

    def _apply_stakeholder_mediation(self, conflicts: List[ConflictState],
                                   system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Apply stakeholder mediation for de-escalation."""
        mediation_effectiveness = system_state.get('mediation_capacity', 0.5)
        total_reduction = 0.0
        affected_conflicts = 0

        for conflict in conflicts:
            # Mediation more effective for multi-stakeholder conflicts
            stakeholder_count = 2 if conflict.secondary_entity_id else 1
            mediation_factor = mediation_effectiveness * (stakeholder_count / 3.0)

            reduction = conflict.intensity * mediation_factor * dt * 0.2
            conflict.intensity = max(0.0, conflict.intensity - reduction)
            total_reduction += reduction
            affected_conflicts += 1

        return {
            'reduction': total_reduction,
            'conflicts_affected': affected_conflicts
        }

    def _apply_resource_reallocation(self, conflicts: List[ConflictState],
                                   system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Apply resource reallocation to reduce conflict intensity."""
        resource_availability = system_state.get('resource_availability', 0.5)
        total_reduction = 0.0
        affected_conflicts = 0

        # Resource reallocation helps resource-based conflicts
        for conflict in conflicts:
            if conflict.conflict_type.value in ['resource_contention', 'capacity_overload']:
                reduction = conflict.intensity * resource_availability * dt * 0.15
                conflict.intensity = max(0.0, conflict.intensity - reduction)
                total_reduction += reduction
                affected_conflicts += 1

        return {
            'reduction': total_reduction,
            'conflicts_affected': affected_conflicts
        }

    def predict_escalation_risks(self, conflicts: List[ConflictState], system_state: Dict[str, Any],
                               prediction_horizon: int = 10) -> Dict[str, Any]:
        """
        Predict escalation risks over a future time horizon.

        Args:
            conflicts: Current conflicts
            system_state: Current system state
            prediction_horizon: Steps to predict ahead

        Returns:
            Escalation risk predictions
        """
        predictions = {
            'escalation_probability': 0.0,
            'critical_events': [],
            'risk_timeline': [],
            'intervention_points': [],
            'confidence_level': 0.0
        }

        if not conflicts:
            predictions['confidence_level'] = 1.0
            return predictions

        # Calculate baseline escalation probability
        avg_intensity = np.mean([c.intensity for c in conflicts])
        escalation_trend = system_state.get('escalation_trend', 0.0)

        for step in range(1, prediction_horizon + 1):
            # Predict intensity at this step
            predicted_intensity = avg_intensity + escalation_trend * step
            predicted_intensity = min(1.0, max(0.0, predicted_intensity))

            risk_level = predicted_intensity

            predictions['risk_timeline'].append({
                'step': step,
                'predicted_intensity': predicted_intensity,
                'risk_level': risk_level
            })

            # Identify critical events
            if predicted_intensity > 0.9:
                predictions['critical_events'].append({
                    'step': step,
                    'event_type': 'critical_escalation',
                    'severity': 'catastrophic'
                })
            elif predicted_intensity > 0.7:
                predictions['critical_events'].append({
                    'step': step,
                    'event_type': 'severe_escalation',
                    'severity': 'high'
                })

            # Intervention points
            if predicted_intensity > 0.6 and step <= 5:
                predictions['intervention_points'].append({
                    'step': step,
                    'recommended_action': 'preventive_deescalation'
                })

        # Overall escalation probability
        max_predicted_risk = max([p['risk_level'] for p in predictions['risk_timeline']]) if predictions['risk_timeline'] else 0.0
        predictions['escalation_probability'] = max_predicted_risk
        predictions['confidence_level'] = 0.7  # Base confidence

        return predictions

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
