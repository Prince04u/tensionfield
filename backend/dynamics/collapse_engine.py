"""
TensionField Collapse Engine

Advanced system collapse dynamics for role failure, identity breakdown, and system disintegration.
Manages collapse triggers, cascading failures, and recovery from collapse states.

Target: Comprehensive collapse and recovery mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState, ConflictState, EntityStatus
from ..config import config

logger = logging.getLogger(__name__)


class CollapseTrigger(Enum):
    """Triggers for system collapse."""
    CRITICAL_TENSION = "critical_tension"
    ROLE_CASCADE_FAILURE = "role_cascade_failure"
    IDENTITY_BREAKDOWN = "identity_breakdown"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    EXTERNAL_SHOCK = "external_shock"


class CollapseMechanism(Enum):
    """Mechanisms of system collapse."""
    CASCADE_FAILURE = "cascade_failure"
    SYSTEMIC_OVERLOAD = "systemic_overload"
    IDENTITY_FRAGMENTATION = "identity_fragmentation"
    RESOURCE_STARVATION = "resource_starvation"
    FEEDBACK_AMPLIFICATION = "feedback_amplification"


class RecoveryStrategy(Enum):
    """Strategies for recovery from collapse."""
    GRADUAL_REBUILD = "gradual_rebuild"
    SYSTEM_RESET = "system_reset"
    EXTERNAL_INTERVENTION = "external_intervention"
    ADAPTIVE_RECOVERY = "adaptive_recovery"


class CollapseEngine:
    """
    Comprehensive collapse management engine handling:

    - Collapse trigger detection and prediction
    - Multi-mechanism collapse processes
    - Cascade failure propagation and containment
    - Recovery strategy selection and execution
    - Adaptive resilience building
    - Post-collapse system stabilization
    """

    def __init__(self):
        self.collapse_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.collapse_history = defaultdict(list)
        self.recovery_patterns = {}
        self.resilience_factors = {}
        self.performance_metrics = {
            "collapse_detections": 0,
            "cascade_preventions": 0,
            "recovery_executions": 0,
            "resilience_building": 0,
            "stabilization_events": 0,
            "prediction_accuracy": 0
        }

    def detect_collapse_triggers(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                               conflicts: List[ConflictState], system_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect potential collapse triggers in the system.

        Args:
            actor_state: Current actor state
            role_states: Current role states
            conflicts: Active conflicts
            system_state: System-wide state

        Returns:
            Collapse trigger analysis
        """
        self.performance_metrics["collapse_detections"] += 1

        collapse_analysis = {
            'collapse_triggers': [],
            'collapse_probability': 0.0,
            'vulnerable_components': [],
            'cascade_potential': 0.0,
            'time_to_collapse': None,
            'prevention_measures': []
        }

        # Check various collapse triggers
        tension_trigger = self._check_tension_collapse_trigger(actor_state)
        role_trigger = self._check_role_collapse_trigger(role_states)
        identity_trigger = self._check_identity_collapse_trigger(actor_state)
        resource_trigger = self._check_resource_collapse_trigger(system_state)

        triggers = [tension_trigger, role_trigger, identity_trigger, resource_trigger]

        for trigger in triggers:
            if trigger['triggered']:
                collapse_analysis['collapse_triggers'].append(trigger)
                collapse_analysis['collapse_probability'] = max(collapse_analysis['collapse_probability'],
                                                              trigger['probability'])
                collapse_analysis['vulnerable_components'].extend(trigger.get('vulnerable_components', []))

        # Calculate cascade potential
        collapse_analysis['cascade_potential'] = self._calculate_cascade_potential(
            collapse_analysis['vulnerable_components'], role_states, conflicts
        )

        # Estimate time to collapse
        if collapse_analysis['collapse_probability'] > 0.5:
            collapse_analysis['time_to_collapse'] = self._estimate_time_to_collapse(
                collapse_analysis['collapse_probability'], system_state
            )

        # Generate prevention measures
        if collapse_analysis['collapse_probability'] > 0.3:
            collapse_analysis['prevention_measures'].append('stability_intervention')
        if collapse_analysis['cascade_potential'] > 0.6:
            collapse_analysis['prevention_measures'].append('cascade_containment')

        return collapse_analysis

    def _check_tension_collapse_trigger(self, actor_state: ActorState) -> Dict[str, Any]:
        """Check for tension-based collapse trigger."""
        tension_ratio = actor_state.current_tension / actor_state.tension_threshold

        trigger = {
            'trigger_type': CollapseTrigger.CRITICAL_TENSION.value,
            'triggered': False,
            'probability': 0.0,
            'vulnerable_components': []
        }

        if tension_ratio > 2.0:
            trigger['triggered'] = True
            trigger['probability'] = min(1.0, (tension_ratio - 2.0) * 0.5 + 0.8)
            trigger['vulnerable_components'] = ['actor_tension']
        elif tension_ratio > 1.5:
            trigger['triggered'] = True
            trigger['probability'] = (tension_ratio - 1.5) * 2.0
            trigger['vulnerable_components'] = ['actor_tension']

        return trigger

    def _check_role_collapse_trigger(self, role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Check for role-based collapse trigger."""
        critical_roles = 0
        failed_roles = 0
        vulnerable_components = []

        for role_id, role_state in role_states.items():
            load_ratio = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0.0

            if load_ratio > 1.5:
                critical_roles += 1
                vulnerable_components.append(f"role_{role_id}")
            elif role_state.stability_index < 0.2:
                failed_roles += 1
                vulnerable_components.append(f"role_{role_id}")

        trigger = {
            'trigger_type': CollapseTrigger.ROLE_CASCADE_FAILURE.value,
            'triggered': False,
            'probability': 0.0,
            'vulnerable_components': vulnerable_components
        }

        # Trigger if too many roles are critical or failed
        total_roles = len(role_states)
        critical_ratio = (critical_roles + failed_roles) / total_roles if total_roles > 0 else 0.0

        if critical_ratio > 0.6:
            trigger['triggered'] = True
            trigger['probability'] = min(1.0, critical_ratio * 1.2)
        elif critical_ratio > 0.4:
            trigger['triggered'] = True
            trigger['probability'] = critical_ratio * 0.8

        return trigger

    def _check_identity_collapse_trigger(self, actor_state: ActorState) -> Dict[str, Any]:
        """Check for identity-based collapse trigger."""
        coherence = actor_state.identity_coherence
        strain = actor_state.identity_strain

        trigger = {
            'trigger_type': CollapseTrigger.IDENTITY_BREAKDOWN.value,
            'triggered': False,
            'probability': 0.0,
            'vulnerable_components': []
        }

        # Identity collapse conditions
        if coherence < 0.2 or strain > 0.9:
            trigger['triggered'] = True
            collapse_severity = (1.0 - coherence) * 0.7 + strain * 0.3
            trigger['probability'] = min(1.0, collapse_severity)
            trigger['vulnerable_components'] = ['actor_identity']

        return trigger

    def _check_resource_collapse_trigger(self, system_state: Dict[str, Any]) -> Dict[str, Any]:
        """Check for resource-based collapse trigger."""
        resource_availability = system_state.get('resource_availability', 1.0)
        resource_pressure = system_state.get('resource_pressure', 0.0)

        trigger = {
            'trigger_type': CollapseTrigger.RESOURCE_EXHAUSTION.value,
            'triggered': False,
            'probability': 0.0,
            'vulnerable_components': []
        }

        if resource_availability < 0.2 or resource_pressure > 0.9:
            trigger['triggered'] = True
            exhaustion_severity = (1.0 - resource_availability) * 0.6 + resource_pressure * 0.4
            trigger['probability'] = min(1.0, exhaustion_severity)
            trigger['vulnerable_components'] = ['system_resources']

        return trigger

    def _calculate_cascade_potential(self, vulnerable_components: List[str],
                                   role_states: Dict[int, RoleState],
                                   conflicts: List[ConflictState]) -> float:
        """Calculate the potential for cascade collapse."""
        if not vulnerable_components:
            return 0.0

        # Count interconnections between vulnerable components
        interconnections = 0
        total_possible = len(vulnerable_components) * (len(vulnerable_components) - 1) / 2

        for i, comp1 in enumerate(vulnerable_components):
            for comp2 in vulnerable_components[i+1:]:
                if self._components_are_connected(comp1, comp2, conflicts):
                    interconnections += 1

        cascade_potential = interconnections / total_possible if total_possible > 0 else 0.0

        # Amplify based on system stress
        stress_amplifier = len(vulnerable_components) * 0.1
        cascade_potential = min(1.0, cascade_potential + stress_amplifier)

        return cascade_potential

    def _components_are_connected(self, comp1: str, comp2: str, conflicts: List[ConflictState]) -> bool:
        """Check if two components are connected through conflicts."""
        # Extract entity IDs
        def get_entity_id(comp):
            if comp.startswith('role_'):
                return int(comp.split('_')[1])
            elif comp.startswith('actor_'):
                return 0  # Actor
            else:
                return -1

        entity1 = get_entity_id(comp1)
        entity2 = get_entity_id(comp2)

        # Check if they share conflicts
        for conflict in conflicts:
            conflict_entities = {conflict.primary_entity_id, conflict.secondary_entity_id or 0}
            if entity1 in conflict_entities and entity2 in conflict_entities:
                return True

        return False

    def _estimate_time_to_collapse(self, collapse_probability: float, system_state: Dict[str, Any]) -> Optional[int]:
        """Estimate time steps until collapse."""
        if collapse_probability < 0.3:
            return None

        # Base time estimate inversely proportional to probability
        base_time = int(20 / collapse_probability)

        # Adjust based on system resilience
        resilience = system_state.get('system_resilience', 0.5)
        adjusted_time = int(base_time * (1.0 + resilience))

        return min(100, max(1, adjusted_time))  # Clamp between 1 and 100 steps

    def execute_collapse_mechanism(self, collapse_triggers: List[Dict[str, Any]],
                                 actor_state: ActorState, role_states: Dict[int, RoleState],
                                 system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """
        Execute collapse mechanisms when triggers are activated.

        Args:
            collapse_triggers: Active collapse triggers
            actor_state: Actor state
            role_states: Role states
            system_state: System state
            dt: Time step

        Returns:
            Collapse execution results
        """
        collapse_results = {
            'collapse_executed': False,
            'mechanism_applied': None,
            'components_affected': [],
            'severity_level': 0.0,
            'cascade_effects': [],
            'system_impact': 0.0
        }

        if not collapse_triggers:
            return collapse_results

        # Determine primary collapse mechanism
        primary_trigger = max(collapse_triggers, key=lambda t: t['probability'])
        mechanism = self._select_collapse_mechanism(primary_trigger)

        collapse_results['collapse_executed'] = True
        collapse_results['mechanism_applied'] = mechanism.value

        # Execute mechanism
        if mechanism == CollapseMechanism.CASCADE_FAILURE:
            results = self._execute_cascade_failure(collapse_triggers, actor_state, role_states, dt)
        elif mechanism == CollapseMechanism.SYSTEMIC_OVERLOAD:
            results = self._execute_systemic_overload(collapse_triggers, actor_state, system_state, dt)
        elif mechanism == CollapseMechanism.IDENTITY_FRAGMENTATION:
            results = self._execute_identity_fragmentation(collapse_triggers, actor_state, dt)
        elif mechanism == CollapseMechanism.RESOURCE_STARVATION:
            results = self._execute_resource_starvation(collapse_triggers, system_state, dt)
        else:
            results = {'affected': [], 'severity': 0.0, 'cascade': []}

        collapse_results.update(results)

        # Record collapse event
        self._record_collapse_event(collapse_results, actor_state.actor_id)

        return collapse_results

    def _select_collapse_mechanism(self, primary_trigger: Dict[str, Any]) -> CollapseMechanism:
        """Select appropriate collapse mechanism based on trigger."""
        trigger_type = primary_trigger.get('trigger_type')

        mechanism_mapping = {
            CollapseTrigger.CRITICAL_TENSION.value: CollapseMechanism.SYSTEMIC_OVERLOAD,
            CollapseTrigger.ROLE_CASCADE_FAILURE.value: CollapseMechanism.CASCADE_FAILURE,
            CollapseTrigger.IDENTITY_BREAKDOWN.value: CollapseMechanism.IDENTITY_FRAGMENTATION,
            CollapseTrigger.RESOURCE_EXHAUSTION.value: CollapseMechanism.RESOURCE_STARVATION
        }

        return mechanism_mapping.get(trigger_type, CollapseMechanism.CASCADE_FAILURE)

    def _execute_cascade_failure(self, collapse_triggers: List[Dict[str, Any]],
                               actor_state: ActorState, role_states: Dict[int, RoleState], dt: float) -> Dict[str, Any]:
        """Execute cascade failure collapse mechanism."""
        affected_roles = []
        cascade_effects = []

        # Start with most vulnerable roles
        vulnerable_role_ids = []
        for trigger in collapse_triggers:
            for component in trigger.get('vulnerable_components', []):
                if component.startswith('role_'):
                    role_id = int(component.split('_')[1])
                    vulnerable_role_ids.append(role_id)

        # Execute cascade
        failed_roles = set()
        for role_id in vulnerable_role_ids:
            if role_id not in failed_roles and role_id in role_states:
                # Fail this role
                role_states[role_id].status = EntityStatus.COLLAPSED
                role_states[role_id].activation_level = 0.0
                role_states[role_id].stability_index = 0.0
                failed_roles.add(role_id)
                affected_roles.append(f"role_{role_id}")

                # Propagate to connected roles
                connected_roles = self._find_connected_roles(role_id, role_states)
                for connected_id in connected_roles:
                    if connected_id not in failed_roles and connected_id in role_states:
                        # Reduce stability of connected roles
                        stability_reduction = 0.3 * dt
                        role_states[connected_id].stability_index = max(0.0,
                            role_states[connected_id].stability_index - stability_reduction)
                        cascade_effects.append(f"stability_reduction_{connected_id}")

        return {
            'components_affected': affected_roles,
            'severity_level': len(affected_roles) * 0.2,
            'cascade_effects': cascade_effects,
            'system_impact': len(affected_roles) * 0.15
        }

    def _find_connected_roles(self, role_id: int, role_states: Dict[int, RoleState]) -> List[int]:
        """Find roles connected to the given role."""
        connected = []

        if role_id not in role_states:
            return connected

        source_role = role_states[role_id]

        for other_id, other_role in role_states.items():
            if other_id == role_id:
                continue

            # Connection criteria: similar priority or high load correlation
            priority_diff = abs(source_role.base_priority - other_role.base_priority)
            if priority_diff < 0.3:
                connected.append(other_id)

        return connected[:3]  # Limit cascade connections

    def _execute_systemic_overload(self, collapse_triggers: List[Dict[str, Any]],
                                 actor_state: ActorState, system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Execute systemic overload collapse mechanism."""
        # Systemic collapse affects multiple system components
        severity = sum(trigger['probability'] for trigger in collapse_triggers) / len(collapse_triggers)

        # Reduce actor capacity dramatically
        capacity_reduction = actor_state.current_capacity * severity * 0.5
        actor_state.current_capacity -= capacity_reduction

        # Increase tension
        tension_increase = (actor_state.tension_threshold - actor_state.current_tension) * severity * 0.3
        actor_state.current_tension += tension_increase

        # Reduce coherence
        coherence_reduction = actor_state.identity_coherence * severity * 0.4
        actor_state.identity_coherence -= coherence_reduction

        return {
            'components_affected': ['actor_capacity', 'actor_tension', 'actor_coherence'],
            'severity_level': severity,
            'cascade_effects': ['system_wide_degradation'],
            'system_impact': severity * 0.8
        }

    def _execute_identity_fragmentation(self, collapse_triggers: List[Dict[str, Any]],
                                      actor_state: ActorState, dt: float) -> Dict[str, Any]:
        """Execute identity fragmentation collapse mechanism."""
        severity = max(trigger['probability'] for trigger in collapse_triggers)

        # Fragment identity coherence
        coherence_destruction = actor_state.identity_coherence * severity
        actor_state.identity_coherence -= coherence_destruction

        # Increase strain dramatically
        strain_increase = (1.0 - actor_state.identity_strain) * severity * 0.8
        actor_state.identity_strain += strain_increase

        return {
            'components_affected': ['actor_identity'],
            'severity_level': severity,
            'cascade_effects': ['identity_fragmentation'],
            'system_impact': severity * 0.9
        }

    def _execute_resource_starvation(self, collapse_triggers: List[Dict[str, Any]],
                                   system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Execute resource starvation collapse mechanism."""
        severity = max(trigger['probability'] for trigger in collapse_triggers)

        # Simulate resource starvation effects
        resource_depletion = system_state.get('resource_availability', 1.0) * severity * 0.6

        # Update system state (would normally affect multiple components)
        system_state['resource_availability'] = max(0.0, system_state.get('resource_availability', 1.0) - resource_depletion)

        return {
            'components_affected': ['system_resources'],
            'severity_level': severity,
            'cascade_effects': ['resource_starvation'],
            'system_impact': severity * 0.7
        }

    def _record_collapse_event(self, collapse_results: Dict[str, Any], actor_id: int):
        """Record collapse event for analysis."""
        collapse_record = {
            'timestamp': datetime.utcnow(),
            'mechanism': collapse_results.get('mechanism_applied'),
            'components_affected': collapse_results.get('components_affected', []),
            'severity_level': collapse_results.get('severity_level', 0.0),
            'system_impact': collapse_results.get('system_impact', 0.0)
        }

        self.collapse_history[actor_id].append(collapse_record)

        # Maintain history limit
        if len(self.collapse_history[actor_id]) > 20:
            self.collapse_history[actor_id] = self.collapse_history[actor_id][-10:]

    def execute_recovery_strategy(self, recovery_strategy: RecoveryStrategy,
                                collapse_state: Dict[str, Any], actor_state: ActorState,
                                role_states: Dict[int, RoleState], system_state: Dict[str, Any],
                                dt: float) -> Dict[str, Any]:
        """
        Execute recovery strategy after collapse.

        Args:
            recovery_strategy: Recovery strategy to execute
            collapse_state: Current collapse state
            actor_state: Actor state
            role_states: Role states
            system_state: System state
            dt: Time step

        Returns:
            Recovery execution results
        """
        self.performance_metrics["recovery_executions"] += 1

        recovery_results = {
            'recovery_strategy': recovery_strategy.value,
            'success_level': 0.0,
            'components_restored': [],
            'stability_recovered': 0.0,
            'time_to_stabilization': 0,
            'side_effects': []
        }

        if recovery_strategy == RecoveryStrategy.GRADUAL_REBUILD:
            results = self._execute_gradual_rebuild(collapse_state, actor_state, role_states, dt)
        elif recovery_strategy == RecoveryStrategy.SYSTEM_RESET:
            results = self._execute_system_reset(collapse_state, actor_state, role_states, system_state, dt)
        elif recovery_strategy == RecoveryStrategy.EXTERNAL_INTERVENTION:
            results = self._execute_external_intervention(collapse_state, actor_state, system_state, dt)
        elif recovery_strategy == RecoveryStrategy.ADAPTIVE_RECOVERY:
            results = self._execute_adaptive_recovery(collapse_state, actor_state, role_states, dt)
        else:
            results = {'success': 0.0, 'restored': [], 'stability': 0.0}

        recovery_results.update(results)

        # Update recovery patterns
        self._update_recovery_patterns(recovery_strategy, recovery_results, actor_state.actor_id)

        return recovery_results

    def _execute_gradual_rebuild(self, collapse_state: Dict[str, Any], actor_state: ActorState,
                               role_states: Dict[int, RoleState], dt: float) -> Dict[str, Any]:
        """Execute gradual rebuild recovery strategy."""
        rebuild_rate = 0.05 * dt  # Slow recovery
        components_restored = []
        stability_recovered = 0.0

        # Restore actor components gradually
        if actor_state.current_capacity < actor_state.base_capacity * 0.8:
            capacity_restoration = actor_state.base_capacity * rebuild_rate * 0.5
            actor_state.current_capacity = min(actor_state.base_capacity,
                                             actor_state.current_capacity + capacity_restoration)
            components_restored.append('actor_capacity')
            stability_recovered += capacity_restoration / actor_state.base_capacity

        if actor_state.identity_coherence < 0.7:
            coherence_restoration = rebuild_rate * 0.3
            actor_state.identity_coherence = min(1.0, actor_state.identity_coherence + coherence_restoration)
            components_restored.append('actor_coherence')
            stability_recovered += coherence_restoration

        # Restore collapsed roles
        for role_state in role_states.values():
            if role_state.status == EntityStatus.COLLAPSED:
                stability_restoration = rebuild_rate * 0.4
                role_state.stability_index = min(1.0, role_state.stability_index + stability_restoration)
                role_state.activation_level = min(0.5, role_state.activation_level + rebuild_rate * 0.2)

                if role_state.stability_index > 0.3:
                    role_state.status = EntityStatus.DEGRADED
                    components_restored.append(f"role_{role_state.role_id}")
                    stability_recovered += stability_restoration

        return {
            'success_level': stability_recovered * 2.0,
            'components_restored': components_restored,
            'stability_recovered': stability_recovered,
            'time_to_stabilization': int(20 / max(0.1, stability_recovered)),
            'side_effects': ['slow_recovery', 'continued_vulnerability']
        }

    def _execute_system_reset(self, collapse_state: Dict[str, Any], actor_state: ActorState,
                            role_states: Dict[int, RoleState], system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Execute system reset recovery strategy."""
        # Aggressive reset and rebuild
        components_restored = []

        # Reset actor to baseline
        actor_state.current_capacity = actor_state.base_capacity * 0.9
        actor_state.current_tension = actor_state.tension_threshold * 0.3
        actor_state.identity_coherence = 0.8
        actor_state.identity_strain = 0.2

        components_restored.extend(['actor_capacity', 'actor_tension', 'actor_coherence'])

        # Reset roles to degraded state
        for role_state in role_states.values():
            if role_state.status == EntityStatus.COLLAPSED:
                role_state.status = EntityStatus.DEGRADED
                role_state.stability_index = 0.4
                role_state.activation_level = 0.2
                role_state.current_load = role_state.max_load * 0.3
                components_restored.append(f"role_{role_state.role_id}")

        # Reset system resources
        system_state['resource_availability'] = 0.8

        stability_recovered = 0.6  # Significant immediate recovery

        return {
            'success_level': 0.8,
            'components_restored': components_restored,
            'stability_recovered': stability_recovered,
            'time_to_stabilization': 5,
            'side_effects': ['system_disruption', 'memory_loss', 'adaptation_required']
        }

    def _execute_external_intervention(self, collapse_state: Dict[str, Any], actor_state: ActorState,
                                    system_state: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Execute external intervention recovery strategy."""
        intervention_strength = system_state.get('intervention_strength', 0.7)

        # External intervention provides immediate but temporary relief
        capacity_boost = actor_state.base_capacity * intervention_strength * 0.4
        actor_state.current_capacity = min(actor_state.base_capacity * 1.2,
                                         actor_state.current_capacity + capacity_boost)

        tension_reduction = actor_state.current_tension * intervention_strength * 0.5
        actor_state.current_tension -= tension_reduction

        coherence_boost = (1.0 - actor_state.identity_coherence) * intervention_strength * 0.3
        actor_state.identity_coherence += coherence_boost

        stability_recovered = (capacity_boost / actor_state.base_capacity +
                             tension_reduction / actor_state.tension_threshold +
                             coherence_boost) / 3.0

        return {
            'success_level': intervention_strength * 0.9,
            'components_restored': ['actor_capacity', 'actor_tension', 'actor_coherence'],
            'stability_recovered': stability_recovered,
            'time_to_stabilization': 3,
            'side_effects': ['dependency_on_external_support', 'temporary_stability']
        }

    def _execute_adaptive_recovery(self, collapse_state: Dict[str, Any], actor_state: ActorState,
                                 role_states: Dict[int, RoleState], dt: float) -> Dict[str, Any]:
        """Execute adaptive recovery strategy."""
        # Adaptive recovery learns from past collapses
        past_recoveries = self.recovery_patterns.get(actor_state.actor_id, {})

        # Use most successful past strategy as template
        best_strategy = None
        best_success = 0.0

        for strategy, records in past_recoveries.items():
            if records:
                avg_success = np.mean([r.get('success_level', 0.0) for r in records])
                if avg_success > best_success:
                    best_success = avg_success
                    best_strategy = strategy

        if best_strategy == 'gradual_rebuild':
            return self._execute_gradual_rebuild(collapse_state, actor_state, role_states, dt)
        elif best_strategy == 'system_reset':
            # Use system reset but with adaptive adjustments
            results = self._execute_system_reset(collapse_state, actor_state, role_states, {}, dt)
            results['success_level'] *= 1.1  # Slight improvement from adaptation
            return results
        else:
            # Default to gradual rebuild
            return self._execute_gradual_rebuild(collapse_state, actor_state, role_states, dt)

    def _update_recovery_patterns(self, strategy: RecoveryStrategy, results: Dict[str, Any], actor_id: int):
        """Update recovery pattern learning."""
        if actor_id not in self.recovery_patterns:
            self.recovery_patterns[actor_id] = defaultdict(list)

        pattern_record = {
            'strategy': strategy.value,
            'success_level': results.get('success_level', 0.0),
            'stability_recovered': results.get('stability_recovered', 0.0),
            'time_to_stabilization': results.get('time_to_stabilization', 0),
            'timestamp': datetime.utcnow()
        }

        self.recovery_patterns[actor_id][strategy.value].append(pattern_record)

        # Maintain pattern history
        if len(self.recovery_patterns[actor_id][strategy.value]) > 10:
            self.recovery_patterns[actor_id][strategy.value] = self.recovery_patterns[actor_id][strategy.value][-5:]

    def build_resilience_factors(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                               collapse_history: List[Dict[str, Any]], dt: float) -> Dict[str, Any]:
        """
        Build resilience factors to prevent future collapses.

        Args:
            actor_state: Actor state
            role_states: Role states
            collapse_history: Historical collapse data
            dt: Time step

        Returns:
            Resilience building results
        """
        self.performance_metrics["resilience_building"] += 1

        resilience_results = {
            'resilience_factors_built': [],
            'improvement_level': 0.0,
            'preventive_measures': [],
            'adaptive_capacity': 0.0
        }

        # Analyze collapse patterns
        if collapse_history:
            frequent_mechanisms = self._analyze_collapse_patterns(collapse_history)

            # Build resilience against frequent collapse types
            for mechanism in frequent_mechanisms:
                if mechanism == 'cascade_failure':
                    # Build cascade prevention resilience
                    actor_state.resilience += 0.05 * dt
                    resilience_results['resilience_factors_built'].append('cascade_prevention')
                    resilience_results['preventive_measures'].append('isolate_critical_components')

                elif mechanism == 'systemic_overload':
                    # Build overload resilience
                    actor_state.base_capacity += actor_state.base_capacity * 0.02 * dt
                    resilience_results['resilience_factors_built'].append('capacity_expansion')
                    resilience_results['preventive_measures'].append('load_balancing_protocols')

                elif mechanism == 'identity_fragmentation':
                    # Build identity resilience
                    identity_resilience_boost = 0.03 * dt
                    actor_state.identity_coherence = min(1.0, actor_state.identity_coherence + identity_resilience_boost)
                    resilience_results['resilience_factors_built'].append('identity_stabilization')

        # General resilience building
        general_resilience = 0.02 * dt
        actor_state.resilience = min(1.0, actor_state.resilience + general_resilience)
        resilience_results['resilience_factors_built'].append('general_resilience')

        # Calculate improvement level
        resilience_results['improvement_level'] = len(resilience_results['resilience_factors_built']) * 0.1

        # Adaptive capacity
        resilience_results['adaptive_capacity'] = actor_state.resilience * 0.8

        return resilience_results

    def _analyze_collapse_patterns(self, collapse_history: List[Dict[str, Any]]) -> List[str]:
        """Analyze patterns in collapse history."""
        mechanism_counts = defaultdict(int)

        for collapse in collapse_history:
            mechanism = collapse.get('mechanism')
            if mechanism:
                mechanism_counts[mechanism] += 1

        # Return mechanisms that occur frequently
        frequent_mechanisms = [mech for mech, count in mechanism_counts.items() if count >= 2]

        return frequent_mechanisms

    def predict_collapse_events(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                              system_state: Dict[str, Any], prediction_horizon: int = 20) -> Dict[str, Any]:
        """
        Predict potential collapse events in the future.

        Args:
            actor_state: Actor state
            role_states: Role states
            system_state: System state
            prediction_horizon: Steps to predict ahead

        Returns:
            Collapse prediction results
        """
        predictions = {
            'collapse_probability': 0.0,
            'critical_events': [],
            'vulnerability_timeline': [],
            'intervention_points': [],
            'confidence_level': 0.0
        }

        # Current vulnerability assessment
        current_vulnerability = self._assess_current_vulnerability(actor_state, role_states, system_state)

        # Predict vulnerability evolution
        vulnerability_trend = 0.01  # Slight upward trend assumption

        for step in range(1, prediction_horizon + 1):
            predicted_vulnerability = current_vulnerability + vulnerability_trend * step
            predicted_vulnerability = min(1.0, max(0.0, predicted_vulnerability))

            predictions['vulnerability_timeline'].append({
                'step': step,
                'vulnerability': predicted_vulnerability
            })

            # Identify critical events
            if predicted_vulnerability > 0.9:
                predictions['critical_events'].append({
                    'step': step,
                    'event_type': 'system_collapse',
                    'severity': 'catastrophic'
                })
            elif predicted_vulnerability > 0.7:
                predictions['critical_events'].append({
                    'step': step,
                    'event_type': 'major_disruption',
                    'severity': 'high'
                })

            # Intervention points
            if predicted_vulnerability > 0.6 and step <= 10:
                predictions['intervention_points'].append({
                    'step': step,
                    'recommended_action': 'preemptive_stabilization'
                })

        # Overall collapse probability
        max_predicted_vulnerability = max([p['vulnerability'] for p in predictions['vulnerability_timeline']]) if predictions['vulnerability_timeline'] else 0.0
        predictions['collapse_probability'] = max_predicted_vulnerability
        predictions['confidence_level'] = 0.65

        return predictions

    def _assess_current_vulnerability(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                    system_state: Dict[str, Any]) -> float:
        """Assess current system vulnerability to collapse."""
        vulnerability_factors = []

        # Actor vulnerability
        tension_vulnerability = actor_state.current_tension / actor_state.tension_threshold
        coherence_vulnerability = 1.0 - actor_state.identity_coherence
        capacity_vulnerability = 1.0 - (actor_state.current_capacity / actor_state.base_capacity)

        vulnerability_factors.extend([tension_vulnerability, coherence_vulnerability, capacity_vulnerability])

        # Role vulnerability
        role_vulnerabilities = []
        for role_state in role_states.values():
            load_vulnerability = role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0.0
            stability_vulnerability = 1.0 - role_state.stability_index
            role_vulnerabilities.extend([load_vulnerability, stability_vulnerability])

        if role_vulnerabilities:
            vulnerability_factors.append(np.mean(role_vulnerabilities))

        # System vulnerability
        resource_vulnerability = system_state.get('resource_scarcity', 0.0)
        conflict_vulnerability = system_state.get('conflict_intensity', 0.0)

        vulnerability_factors.extend([resource_vulnerability, conflict_vulnerability])

        # Overall vulnerability
        overall_vulnerability = np.mean(vulnerability_factors) if vulnerability_factors else 0.0

        return min(1.0, overall_vulnerability)

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
