"""
TensionField Identity Strain Engine

Advanced identity strain modeling and coherence management for actor role conflicts
and psychological tension dynamics.

Target: Comprehensive identity strain mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState, ConflictState
from ..config import config

logger = logging.getLogger(__name__)


class StrainType(Enum):
    """Types of identity strain."""
    ROLE_CONFLICT = "role_conflict"
    VALUE_DISEquilibrium = "value_disequilibrium"
    SELF_CONSISTENCY = "self_consistency"
    SOCIAL_EXPECTATION = "social_expectation"
    ADAPTATION_STRESS = "adaptation_stress"


class StrainMechanism(Enum):
    """Mechanisms for strain generation and relief."""
    COGNITIVE_DISSONANCE = "cognitive_dissonance"
    ROLE_IDENTITY_THREAT = "role_identity_threat"
    VALUE_VIOLATION = "value_violation"
    SOCIAL_COMPARISON = "social_comparison"
    ADAPTATION_OVERLOAD = "adaptation_overload"


class StrainEngine:
    """
    Comprehensive identity strain management engine handling:

    - Cognitive dissonance calculation and management
    - Role identity threat assessment
    - Value violation detection
    - Social comparison dynamics
    - Adaptation stress modeling
    - Strain relief mechanisms
    - Identity coherence restoration
    """

    def __init__(self):
        self.strain_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.strain_history = defaultdict(list)
        self.cognitive_patterns = {}
        self.performance_metrics = {
            "strain_calculations": 0,
            "dissonance_measurements": 0,
            "threat_assessments": 0,
            "relief_applications": 0,
            "coherence_restoration": 0,
            "adaptation_tracking": 0
        }

    def calculate_identity_strain(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                active_conflicts: Dict[Tuple[int, int], ConflictState],
                                social_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Calculate comprehensive identity strain for an actor.

        Args:
            actor_state: Current actor state
            role_states: Active role states
            active_conflicts: Current role conflicts
            social_context: Social context factors

        Returns:
            Identity strain analysis
        """
        self.performance_metrics["strain_calculations"] += 1

        strain_analysis = {
            'total_strain': 0.0,
            'strain_sources': {},
            'strain_mechanisms': {},
            'coherence_impact': 0.0,
            'adaptation_stress': 0.0,
            'relief_opportunities': [],
            'critical_strain_indicators': []
        }

        # Calculate different types of strain
        role_conflict_strain = self._calculate_role_conflict_strain(actor_state, role_states, active_conflicts)
        value_strain = self._calculate_value_disequilibrium_strain(actor_state, role_states)
        consistency_strain = self._calculate_self_consistency_strain(actor_state, role_states)
        social_strain = self._calculate_social_expectation_strain(actor_state, social_context or {})
        adaptation_strain = self._calculate_adaptation_stress(actor_state, role_states)

        strain_analysis['strain_sources'] = {
            'role_conflict': role_conflict_strain,
            'value_disequilibrium': value_strain,
            'self_consistency': consistency_strain,
            'social_expectation': social_strain,
            'adaptation_stress': adaptation_strain
        }

        # Calculate strain mechanisms
        cognitive_dissonance = self._calculate_cognitive_dissonance(role_conflict_strain, value_strain)
        identity_threat = self._calculate_identity_threat(consistency_strain, social_strain)
        value_violation = self._calculate_value_violation(value_strain, adaptation_strain)

        strain_analysis['strain_mechanisms'] = {
            'cognitive_dissonance': cognitive_dissonance,
            'identity_threat': identity_threat,
            'value_violation': value_violation
        }

        # Calculate total strain
        mechanism_weights = {'cognitive_dissonance': 0.4, 'identity_threat': 0.4, 'value_violation': 0.2}
        total_strain = sum(mechanism * mechanism_weights[mech] for mech, mechanism in strain_analysis['strain_mechanisms'].items())
        strain_analysis['total_strain'] = min(1.0, total_strain)

        # Calculate coherence impact
        strain_analysis['coherence_impact'] = total_strain * 0.6  # Strain directly impacts coherence

        # Calculate adaptation stress
        strain_analysis['adaptation_stress'] = adaptation_strain + total_strain * 0.2

        # Identify relief opportunities
        strain_analysis['relief_opportunities'] = self._identify_relief_opportunities(strain_analysis)

        # Check for critical strain indicators
        strain_analysis['critical_strain_indicators'] = self._assess_critical_strain_indicators(strain_analysis, actor_state)

        # Update actor strain state
        actor_state.identity_strain = strain_analysis['total_strain']

        return strain_analysis

    def _calculate_role_conflict_strain(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                       active_conflicts: Dict[Tuple[int, int], ConflictState]) -> float:
        """Calculate strain from role conflicts."""
        if not active_conflicts:
            return 0.0

        total_conflict_intensity = sum(conflict.intensity for conflict in active_conflicts.values())
        avg_conflict_intensity = total_conflict_intensity / len(active_conflicts)

        # Strain increases with number of conflicts and their intensity
        conflict_count_factor = min(1.0, len(active_conflicts) / 5.0)  # Diminishing returns after 5 conflicts
        intensity_factor = avg_conflict_intensity

        # Role importance amplifies strain
        important_roles = sum(1 for role in role_states.values() if role.calculate_effective_priority() > 0.7)
        importance_factor = important_roles / len(role_states) if role_states else 0.0

        role_conflict_strain = (conflict_count_factor * 0.4 + intensity_factor * 0.4 + importance_factor * 0.2)

        return min(1.0, role_conflict_strain)

    def _calculate_value_disequilibrium_strain(self, actor_state: ActorState, role_states: Dict[int, RoleState]) -> float:
        """Calculate strain from value disequilibrium between roles."""
        if len(role_states) < 2:
            return 0.0

        # Calculate pairwise value differences between roles
        value_differences = []
        roles_list = list(role_states.values())

        for i in range(len(roles_list)):
            for j in range(i + 1, len(roles_list)):
                role1, role2 = roles_list[i], roles_list[j]

                # Simplified value compatibility (based on priority differences)
                value_compatibility = 1.0 - abs(role1.base_priority - role2.base_priority)
                value_differences.append(1.0 - value_compatibility)

        if not value_differences:
            return 0.0

        avg_value_difference = np.mean(value_differences)

        # Scale by role activation levels
        activation_weighted_strain = avg_value_difference * np.mean([r.activation_level for r in roles_list])

        return min(1.0, activation_weighted_strain)

    def _calculate_self_consistency_strain(self, actor_state: ActorState, role_states: Dict[int, RoleState]) -> float:
        """Calculate strain from self-consistency violations."""
        consistency_strain = 0.0

        # Check for role activation patterns that violate consistency
        active_roles = [role for role in role_states.values() if role.activation_level > 0.1]

        if len(active_roles) > 1:
            # Calculate activation entropy (high entropy = inconsistent activation)
            activations = np.array([role.activation_level for role in active_roles])
            activations = activations[activations > 0]  # Remove zeros for entropy calculation

            if len(activations) > 1:
                # Normalize
                activations = activations / np.sum(activations)
                # Calculate entropy
                entropy = -np.sum(activations * np.log(activations))
                max_entropy = np.log(len(activations))

                # High entropy indicates inconsistent activation (strain)
                entropy_ratio = entropy / max_entropy if max_entropy > 0 else 0.0
                consistency_strain += entropy_ratio * 0.5

            # Check for extreme activation differences
            if len(active_roles) >= 2:
                activation_range = max(r.activation_level for r in active_roles) - min(r.activation_level for r in active_roles)
                consistency_strain += activation_range * 0.3

        return min(1.0, consistency_strain)

    def _calculate_social_expectation_strain(self, actor_state: ActorState, social_context: Dict[str, Any]) -> float:
        """Calculate strain from social expectation mismatches."""
        social_strain = 0.0

        # Social pressure from context
        social_pressure = social_context.get('social_pressure', 0.0)
        social_strain += social_pressure * 0.4

        # Group conformity pressure
        conformity_pressure = social_context.get('conformity_pressure', 0.0)
        social_strain += conformity_pressure * 0.3

        # Status inconsistency
        status_inconsistency = social_context.get('status_inconsistency', 0.0)
        social_strain += status_inconsistency * 0.3

        return min(1.0, social_strain)

    def _calculate_adaptation_stress(self, actor_state: ActorState, role_states: Dict[int, RoleState]) -> float:
        """Calculate adaptation stress from role changes."""
        self.performance_metrics["adaptation_tracking"] += 1

        adaptation_stress = 0.0

        # Track role activation changes (simplified - would need historical data)
        current_activations = {role_id: role.activation_level for role_id, role in role_states.items()}

        # Calculate activation volatility (changes over time would be tracked here)
        # For now, use current stability as inverse indicator
        stability_avg = np.mean([role.stability_index for role in role_states.values()]) if role_states else 1.0
        adaptation_stress += (1.0 - stability_avg) * 0.4

        # Load change stress
        load_variability = np.std([role.current_load for role in role_states.values()]) if role_states else 0.0
        max_load = max([role.max_load for role in role_states.values()]) if role_states else 1.0
        load_variability_ratio = load_variability / max_load if max_load > 0 else 0.0
        adaptation_stress += load_variability_ratio * 0.3

        # Role count stress (more roles = more adaptation stress)
        role_count = len([r for r in role_states.values() if r.activation_level > 0.05])
        role_count_stress = min(1.0, role_count / 10.0)  # Diminishing returns
        adaptation_stress += role_count_stress * 0.3

        return min(1.0, adaptation_stress)

    def _calculate_cognitive_dissonance(self, role_conflict_strain: float, value_strain: float) -> float:
        """Calculate cognitive dissonance from conflicting cognitions."""
        self.performance_metrics["dissonance_measurements"] += 1

        # Cognitive dissonance increases with conflicting role demands and values
        dissonance = (role_conflict_strain * 0.6 + value_strain * 0.4)

        # Non-linear amplification for high conflict levels
        if dissonance > 0.5:
            dissonance = 0.5 + (dissonance - 0.5) * 1.5

        return min(1.0, dissonance)

    def _calculate_identity_threat(self, consistency_strain: float, social_strain: float) -> float:
        """Calculate identity threat from consistency and social pressures."""
        self.performance_metrics["threat_assessments"] += 1

        # Identity threat from internal inconsistency and external pressure
        threat = (consistency_strain * 0.5 + social_strain * 0.5)

        # Amplification when both are high
        if consistency_strain > 0.4 and social_strain > 0.4:
            threat *= 1.3

        return min(1.0, threat)

    def _calculate_value_violation(self, value_strain: float, adaptation_strain: float) -> float:
        """Calculate value violation strain."""
        # Value violation from value conflicts and adaptation difficulties
        violation = (value_strain * 0.7 + adaptation_strain * 0.3)

        # Severe when adaptation is high but values are misaligned
        if adaptation_strain > 0.6 and value_strain > 0.4:
            violation *= 1.2

        return min(1.0, violation)

    def _identify_relief_opportunities(self, strain_analysis: Dict[str, Any]) -> List[str]:
        """Identify opportunities for strain relief."""
        opportunities = []

        total_strain = strain_analysis['total_strain']

        if total_strain > 0.7:
            opportunities.append('immediate_role_reduction')
        elif total_strain > 0.5:
            opportunities.append('selective_role_deactivation')

        # Source-specific relief
        strain_sources = strain_analysis['strain_sources']

        if strain_sources.get('role_conflict', 0.0) > 0.4:
            opportunities.append('conflict_resolution_focus')

        if strain_sources.get('value_disequilibrium', 0.0) > 0.4:
            opportunities.append('value_alignment_work')

        if strain_sources.get('adaptation_stress', 0.0) > 0.4:
            opportunities.append('adaptation_support')

        # Mechanism-specific relief
        strain_mechanisms = strain_analysis['strain_mechanisms']

        if strain_mechanisms.get('cognitive_dissonance', 0.0) > 0.5:
            opportunities.append('cognitive_restructuring')

        if strain_mechanisms.get('identity_threat', 0.0) > 0.5:
            opportunities.append('identity_affirmation')

        return opportunities

    def _assess_critical_strain_indicators(self, strain_analysis: Dict[str, Any], actor_state: ActorState) -> List[str]:
        """Assess critical strain indicators."""
        indicators = []

        total_strain = strain_analysis['total_strain']

        if total_strain > 0.9:
            indicators.append('critical_identity_crisis')
        elif total_strain > 0.7:
            indicators.append('severe_identity_strain')

        # Coherence breakdown
        coherence_impact = strain_analysis['coherence_impact']
        if coherence_impact > 0.8:
            indicators.append('coherence_breakdown_imminent')
        elif coherence_impact > 0.6:
            indicators.append('coherence_degradation')

        # Mechanism-specific indicators
        strain_mechanisms = strain_analysis['strain_mechanisms']

        if strain_mechanisms.get('cognitive_dissonance', 0.0) > 0.8:
            indicators.append('severe_cognitive_dissonance')

        if strain_mechanisms.get('identity_threat', 0.0) > 0.8:
            indicators.append('identity_threat_critical')

        return indicators

    def apply_strain_relief_mechanism(self, relief_mechanism: str, actor_state: ActorState,
                                    role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """
        Apply a strain relief mechanism.

        Args:
            relief_mechanism: Type of relief mechanism
            actor_state: Actor state
            role_states: Role states
            intensity: Relief intensity (0.0-1.0)

        Returns:
            Relief application results
        """
        self.performance_metrics["relief_applications"] += 1

        relief_results = {
            'strain_reduced': 0.0,
            'coherence_improved': 0.0,
            'stability_effects': {},
            'side_effects': [],
            'effectiveness': 0.0
        }

        if relief_mechanism == 'immediate_role_reduction':
            results = self._apply_immediate_role_reduction_relief(actor_state, role_states, intensity)
        elif relief_mechanism == 'selective_role_deactivation':
            results = self._apply_selective_role_deactivation_relief(actor_state, role_states, intensity)
        elif relief_mechanism == 'conflict_resolution_focus':
            results = self._apply_conflict_resolution_focus_relief(actor_state, role_states, intensity)
        elif relief_mechanism == 'cognitive_restructuring':
            results = self._apply_cognitive_restructuring_relief(actor_state, intensity)
        elif relief_mechanism == 'identity_affirmation':
            results = self._apply_identity_affirmation_relief(actor_state, intensity)
        else:
            results = {'strain_reduced': 0.0, 'coherence_improved': 0.0, 'effectiveness': 0.0}

        relief_results.update(results)
        return relief_results

    def _apply_immediate_role_reduction_relief(self, actor_state: ActorState,
                                             role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply immediate role reduction for strain relief."""
        # Deactivate lowest priority roles
        active_roles = [(rid, role) for rid, role in role_states.items() if role.activation_level > 0.1]
        active_roles.sort(key=lambda x: x[1].calculate_effective_priority())

        roles_to_deactivate = int(len(active_roles) * intensity * 0.3)  # Deactivate up to 30% of roles

        strain_reduction = 0.0
        deactivated_count = 0

        for role_id, role in active_roles[:roles_to_deactivate]:
            original_activation = role.activation_level
            role.activation_level *= (1.0 - intensity)
            strain_reduction += original_activation * intensity * 0.4
            deactivated_count += 1

        coherence_improvement = strain_reduction * 0.3

        return {
            'strain_reduced': strain_reduction,
            'coherence_improved': coherence_improvement,
            'stability_effects': {'roles_deactivated': deactivated_count},
            'side_effects': ['reduced_role_capacity', 'potential_productivity_loss'],
            'effectiveness': 0.8
        }

    def _apply_selective_role_deactivation_relief(self, actor_state: ActorState,
                                                role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply selective role deactivation based on conflict contribution."""
        # Find roles with highest conflict contribution
        role_conflicts = [(rid, role.conflict_count) for rid, role in role_states.items()]
        role_conflicts.sort(key=lambda x: x[1], reverse=True)

        roles_to_adjust = int(len(role_conflicts) * intensity * 0.4)

        strain_reduction = 0.0
        adjusted_count = 0

        for role_id, conflict_count in role_conflicts[:roles_to_adjust]:
            role = role_states[role_id]
            conflict_contribution = min(1.0, conflict_count * 0.1)
            activation_reduction = conflict_contribution * intensity * 0.5

            role.activation_level *= (1.0 - activation_reduction)
            strain_reduction += conflict_contribution * intensity * 0.3
            adjusted_count += 1

        coherence_improvement = strain_reduction * 0.4

        return {
            'strain_reduced': strain_reduction,
            'coherence_improved': coherence_improvement,
            'stability_effects': {'roles_adjusted': adjusted_count},
            'side_effects': ['selective_capacity_reduction'],
            'effectiveness': 0.7
        }

    def _apply_conflict_resolution_focus_relief(self, actor_state: ActorState,
                                             role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply conflict resolution focused relief."""
        # Improve priority alignment between conflicting roles
        strain_reduction = 0.0

        # Simplified: reduce priority differences
        priorities = [(rid, role.base_priority) for rid, role in role_states.items()]
        priorities.sort(key=lambda x: x[1])

        for i in range(len(priorities) - 1):
            role1_id, pri1 = priorities[i]
            role2_id, pri2 = priorities[i + 1]

            if abs(pri1 - pri2) < 0.3:  # Close priorities = potential conflict
                # Adjust to create clearer separation
                adjustment = abs(pri1 - pri2) * intensity * 0.2
                role_states[role1_id].current_priority -= adjustment * 0.5
                role_states[role2_id].current_priority += adjustment * 0.5

                strain_reduction += adjustment * 0.5

        coherence_improvement = strain_reduction * 0.5

        return {
            'strain_reduced': strain_reduction,
            'coherence_improved': coherence_improvement,
            'stability_effects': {'priority_alignments': len(priorities) - 1},
            'side_effects': ['priority_structure_changes'],
            'effectiveness': 0.6
        }

    def _apply_cognitive_restructuring_relief(self, actor_state: ActorState, intensity: float) -> Dict[str, Any]:
        """Apply cognitive restructuring for dissonance relief."""
        # Reduce cognitive dissonance through reframing
        dissonance_reduction = actor_state.identity_strain * intensity * 0.6
        coherence_improvement = dissonance_reduction * 0.7

        # Update actor state
        actor_state.identity_strain -= dissonance_reduction

        return {
            'strain_reduced': dissonance_reduction,
            'coherence_improved': coherence_improvement,
            'stability_effects': {'cognitive_restructuring': True},
            'side_effects': ['temporary_confusion', 'adaptation_period'],
            'effectiveness': 0.5
        }

    def _apply_identity_affirmation_relief(self, actor_state: ActorState, intensity: float) -> Dict[str, Any]:
        """Apply identity affirmation for threat relief."""
        # Strengthen identity coherence through affirmation
        coherence_boost = (1.0 - actor_state.identity_coherence) * intensity * 0.4
        strain_reduction = actor_state.identity_strain * intensity * 0.5

        actor_state.identity_coherence += coherence_boost
        actor_state.identity_strain -= strain_reduction

        return {
            'strain_reduced': strain_reduction,
            'coherence_improved': coherence_boost,
            'stability_effects': {'identity_affirmation': True},
            'side_effects': ['temporary_vulnerability'],
            'effectiveness': 0.6
        }

    def monitor_strain_evolution(self, actor_state: ActorState, time_window: int = 50) -> Dict[str, Any]:
        """
        Monitor strain evolution over time.

        Args:
            actor_state: Actor state
            time_window: Time window for analysis

        Returns:
            Strain evolution analysis
        """
        history = self.strain_history.get(actor_state.actor_id, [])

        if len(history) < 2:
            return {'analysis': 'insufficient_history'}

        recent_history = history[-time_window:] if len(history) > time_window else history

        evolution_analysis = {
            'strain_trend': 'stable',
            'volatility': 0.0,
            'critical_periods': [],
            'recovery_phases': [],
            'chronic_strain_level': 0.0
        }

        # Calculate trend
        strains = [record['total_strain'] for record in recent_history]
        if len(strains) >= 2:
            trend = np.polyfit(range(len(strains)), strains, 1)[0]

            if trend > 0.001:
                evolution_analysis['strain_trend'] = 'increasing'
            elif trend < -0.001:
                evolution_analysis['strain_trend'] = 'decreasing'

        # Calculate volatility
        evolution_analysis['volatility'] = np.std(strains) if strains else 0.0

        # Identify critical periods
        threshold = 0.7
        critical_periods = []
        current_period = None

        for i, record in enumerate(recent_history):
            strain = record['total_strain']
            timestamp = record.get('timestamp', datetime.utcnow())

            if strain > threshold:
                if current_period is None:
                    current_period = {'start': i, 'peak_strain': strain}
                else:
                    current_period['peak_strain'] = max(current_period['peak_strain'], strain)
            else:
                if current_period is not None:
                    current_period['end'] = i - 1
                    current_period['duration'] = current_period['end'] - current_period['start'] + 1
                    critical_periods.append(current_period)
                    current_period = None

        evolution_analysis['critical_periods'] = critical_periods

        # Calculate chronic strain level
        chronic_threshold = 0.4
        chronic_measurements = sum(1 for s in strains if s > chronic_threshold)
        evolution_analysis['chronic_strain_level'] = chronic_measurements / len(strains) if strains else 0.0

        return evolution_analysis

    def predict_strain_critical_events(self, actor_state: ActorState, prediction_horizon: int = 20) -> Dict[str, Any]:
        """
        Predict critical strain events in the future.

        Args:
            actor_state: Actor state
            prediction_horizon: Steps to predict ahead

        Returns:
            Strain prediction results
        """
        history = self.strain_history.get(actor_state.actor_id, [])

        if len(history) < 3:
            return {'predictions': 'insufficient_data'}

        recent_strains = [record['total_strain'] for record in history[-10:]]

        predictions = {
            'critical_events': [],
            'strain_trajectory': [],
            'intervention_points': [],
            'risk_assessment': 'low'
        }

        # Simple trend-based prediction
        if len(recent_strains) >= 2:
            trend = np.polyfit(range(len(recent_strains)), recent_strains, 1)[0]
            current_strain = recent_strains[-1]

            for step in range(1, prediction_horizon + 1):
                predicted_strain = current_strain + trend * step
                predicted_strain = max(0.0, min(1.0, predicted_strain))

                predictions['strain_trajectory'].append({
                    'step': step,
                    'predicted_strain': predicted_strain
                })

                # Check for critical events
                if predicted_strain > 0.9:
                    predictions['critical_events'].append({
                        'step': step,
                        'event_type': 'identity_crisis',
                        'severity': 'catastrophic'
                    })
                elif predicted_strain > 0.7:
                    predictions['critical_events'].append({
                        'step': step,
                        'event_type': 'severe_strain',
                        'severity': 'high'
                    })

                # Intervention points
                if predicted_strain > 0.6 and step <= 5:
                    predictions['intervention_points'].append({
                        'step': step,
                        'recommended_action': 'strain_relief_intervention'
                    })

        # Overall risk assessment
        if predictions['critical_events']:
            severity_levels = [event['severity'] for event in predictions['critical_events']]
            if 'catastrophic' in severity_levels:
                predictions['risk_assessment'] = 'critical'
            elif 'high' in severity_levels:
                predictions['risk_assessment'] = 'high'
            else:
                predictions['risk_assessment'] = 'moderate'

        return predictions

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
