"""
TensionField Identity Coherence Engine

Advanced identity coherence management and restoration for maintaining psychological
integrity during role conflicts and tension dynamics.

Target: Comprehensive coherence modeling and restoration mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ActorState, RoleState
from ..config import config

logger = logging.getLogger(__name__)


class CoherenceFactor(Enum):
    """Factors affecting identity coherence."""
    ROLE_INTEGRATION = "role_integration"
    VALUE_CONSISTENCY = "value_consistency"
    BEHAVIORAL_ALIGNMENT = "behavioral_alignment"
    SELF_CONCEPT_STABILITY = "self_concept_stability"
    SOCIAL_IDENTITY_FIT = "social_identity_fit"


class CoherenceMechanism(Enum):
    """Mechanisms for coherence maintenance and restoration."""
    ROLE_SYNTHESIS = "role_synthesis"
    VALUE_RECONCILIATION = "value_reconciliation"
    BEHAVIORAL_ADAPTATION = "behavioral_adaptation"
    SELF_AFFIRMATION = "self_affirmation"
    SOCIAL_INTEGRATION = "social_integration"


class CoherenceEngine:
    """
    Comprehensive identity coherence management engine handling:

    - Role integration and synthesis
    - Value consistency maintenance
    - Behavioral alignment optimization
    - Self-concept stability preservation
    - Social identity fit management
    - Coherence restoration strategies
    - Identity fragmentation prevention
    """

    def __init__(self):
        self.coherence_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation
        self.coherence_history = defaultdict(list)
        self.synthesis_patterns = {}
        self.performance_metrics = {
            "coherence_calculations": 0,
            "integration_assessments": 0,
            "restoration_applications": 0,
            "synthesis_operations": 0,
            "stability_evaluations": 0,
            "fragmentation_preventions": 0
        }

    def assess_identity_coherence(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                social_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Assess comprehensive identity coherence for an actor.

        Args:
            actor_state: Current actor state
            role_states: Active role states
            social_context: Social context factors

        Returns:
            Coherence assessment results
        """
        self.performance_metrics["coherence_calculations"] += 1

        coherence_assessment = {
            'overall_coherence': 0.0,
            'coherence_factors': {},
            'coherence_mechanisms': {},
            'fragmentation_risk': 0.0,
            'restoration_opportunities': [],
            'stability_indicators': {},
            'coherence_trajectory': []
        }

        # Assess individual coherence factors
        role_integration = self._assess_role_integration(actor_state, role_states)
        value_consistency = self._assess_value_consistency(role_states)
        behavioral_alignment = self._assess_behavioral_alignment(actor_state, role_states)
        self_concept_stability = self._assess_self_concept_stability(actor_state)
        social_identity_fit = self._assess_social_identity_fit(actor_state, social_context or {})

        coherence_assessment['coherence_factors'] = {
            'role_integration': role_integration,
            'value_consistency': value_consistency,
            'behavioral_alignment': behavioral_alignment,
            'self_concept_stability': self_concept_stability,
            'social_identity_fit': social_identity_fit
        }

        # Calculate coherence mechanisms
        synthesis_effectiveness = self._calculate_role_synthesis_effectiveness(role_integration, value_consistency)
        reconciliation_effectiveness = self._calculate_value_reconciliation_effectiveness(value_consistency, behavioral_alignment)
        adaptation_effectiveness = self._calculate_behavioral_adaptation_effectiveness(behavioral_alignment, self_concept_stability)

        coherence_assessment['coherence_mechanisms'] = {
            'role_synthesis': synthesis_effectiveness,
            'value_reconciliation': reconciliation_effectiveness,
            'behavioral_adaptation': adaptation_effectiveness
        }

        # Calculate overall coherence
        factor_weights = {
            'role_integration': 0.25,
            'value_consistency': 0.25,
            'behavioral_alignment': 0.2,
            'self_concept_stability': 0.15,
            'social_identity_fit': 0.15
        }

        overall_coherence = sum(factor * factor_weights[factor_name]
                              for factor_name, factor in coherence_assessment['coherence_factors'].items())
        coherence_assessment['overall_coherence'] = overall_coherence

        # Update actor coherence
        actor_state.identity_coherence = overall_coherence

        # Assess fragmentation risk
        coherence_assessment['fragmentation_risk'] = self._assess_fragmentation_risk(coherence_assessment)

        # Identify restoration opportunities
        coherence_assessment['restoration_opportunities'] = self._identify_restoration_opportunities(coherence_assessment)

        # Calculate stability indicators
        coherence_assessment['stability_indicators'] = self._calculate_stability_indicators(coherence_assessment, actor_state)

        # Generate coherence trajectory
        coherence_assessment['coherence_trajectory'] = self._generate_coherence_trajectory(actor_state)

        return coherence_assessment

    def _assess_role_integration(self, actor_state: ActorState, role_states: Dict[int, RoleState]) -> float:
        """Assess how well roles are integrated into actor identity."""
        self.performance_metrics["integration_assessments"] += 1

        if not role_states:
            return 1.0  # Perfect integration with no roles

        active_roles = [role for role in role_states.values() if role.activation_level > 0.05]

        if len(active_roles) <= 1:
            return 1.0  # Single role or no active roles = high integration

        # Calculate role compatibility matrix
        compatibility_sum = 0.0
        compatibility_count = 0

        for i, role1 in enumerate(active_roles):
            for j, role2 in enumerate(active_roles[i+1:], i+1):
                # Compatibility based on priority alignment and resource overlap
                priority_compatibility = 1.0 - abs(role1.base_priority - role2.base_priority)
                resource_compatibility = 1.0 - min(role1.current_load / role1.max_load if role1.max_load > 0 else 0,
                                                  role2.current_load / role2.max_load if role2.max_load > 0 else 0)

                compatibility = (priority_compatibility * 0.6 + resource_compatibility * 0.4)
                compatibility_sum += compatibility
                compatibility_count += 1

        avg_compatibility = compatibility_sum / compatibility_count if compatibility_count > 0 else 1.0

        # Integration also depends on actor's ability to manage multiple roles
        role_count_penalty = min(0.3, len(active_roles) / 10.0)  # Penalty for too many roles

        integration = avg_compatibility * (1.0 - role_count_penalty)

        return max(0.0, min(1.0, integration))

    def _assess_value_consistency(self, role_states: Dict[int, RoleState]) -> float:
        """Assess value consistency across roles."""
        if len(role_states) <= 1:
            return 1.0

        # Calculate pairwise value differences
        value_differences = []
        roles_list = list(role_states.values())

        for i in range(len(roles_list)):
            for j in range(i + 1, len(roles_list)):
                role1, role2 = roles_list[i], roles_list[j]

                # Value difference based on priority (simplified value representation)
                value_diff = abs(role1.base_priority - role2.base_priority)
                # Normalize and invert (higher difference = lower consistency)
                consistency = 1.0 - min(1.0, value_diff * 2.0)
                value_differences.append(consistency)

        if not value_differences:
            return 1.0

        # Weight by role activation
        weights = [role.activation_level for role in roles_list]
        weighted_consistency = np.average(value_differences, weights=weights[:len(value_differences)])

        return weighted_consistency

    def _assess_behavioral_alignment(self, actor_state: ActorState, role_states: Dict[int, RoleState]) -> float:
        """Assess behavioral alignment across roles."""
        if not role_states:
            return 1.0

        active_roles = [role for role in role_states.values() if role.activation_level > 0.1]

        if len(active_roles) <= 1:
            return 1.0

        # Calculate activation pattern consistency
        activations = np.array([role.activation_level for role in active_roles])
        activation_std = np.std(activations)

        # Lower standard deviation = higher behavioral alignment
        alignment = 1.0 - min(1.0, activation_std * 2.0)

        # Also consider stability
        stability_avg = np.mean([role.stability_index for role in active_roles])
        alignment = alignment * 0.7 + stability_avg * 0.3

        return max(0.0, min(1.0, alignment))

    def _assess_self_concept_stability(self, actor_state: ActorState) -> float:
        """Assess stability of self-concept."""
        # Self-concept stability based on coherence history and current state
        history = self.coherence_history.get(actor_state.actor_id, [])

        if len(history) < 2:
            return 0.8  # Default moderate stability

        recent_coherences = [record['overall_coherence'] for record in history[-10:]]
        stability = 1.0 - np.std(recent_coherences)

        # Current coherence also affects perceived stability
        current_factor = actor_state.identity_coherence

        overall_stability = (stability * 0.6 + current_factor * 0.4)

        return max(0.0, min(1.0, overall_stability))

    def _assess_social_identity_fit(self, actor_state: ActorState, social_context: Dict[str, Any]) -> float:
        """Assess fit with social identity expectations."""
        # Social identity fit based on context factors
        social_pressure = social_context.get('social_pressure', 0.0)
        conformity_pressure = social_context.get('conformity_pressure', 0.0)
        group_alignment = social_context.get('group_alignment', 1.0)

        # Fit decreases with social pressure and increases with group alignment
        fit = group_alignment * (1.0 - social_pressure * 0.4) * (1.0 - conformity_pressure * 0.3)

        return max(0.0, min(1.0, fit))

    def _calculate_role_synthesis_effectiveness(self, role_integration: float, value_consistency: float) -> float:
        """Calculate effectiveness of role synthesis mechanism."""
        synthesis = (role_integration * 0.6 + value_consistency * 0.4)

        # Amplification when both are high
        if role_integration > 0.6 and value_consistency > 0.6:
            synthesis *= 1.2

        return min(1.0, synthesis)

    def _calculate_value_reconciliation_effectiveness(self, value_consistency: float, behavioral_alignment: float) -> float:
        """Calculate effectiveness of value reconciliation mechanism."""
        reconciliation = (value_consistency * 0.5 + behavioral_alignment * 0.5)

        # Effectiveness improves with alignment
        if behavioral_alignment > 0.7:
            reconciliation *= 1.1

        return min(1.0, reconciliation)

    def _calculate_behavioral_adaptation_effectiveness(self, behavioral_alignment: float, self_concept_stability: float) -> float:
        """Calculate effectiveness of behavioral adaptation mechanism."""
        adaptation = (behavioral_alignment * 0.4 + self_concept_stability * 0.6)

        # Stable self-concept enables better adaptation
        if self_concept_stability > 0.8:
            adaptation *= 1.15

        return min(1.0, adaptation)

    def _assess_fragmentation_risk(self, coherence_assessment: Dict[str, Any]) -> float:
        """Assess risk of identity fragmentation."""
        overall_coherence = coherence_assessment['overall_coherence']

        # Base fragmentation risk from low coherence
        fragmentation_risk = 1.0 - overall_coherence

        # Amplify risk from low factor scores
        factors = coherence_assessment['coherence_factors']
        low_factors = sum(1 for factor in factors.values() if factor < 0.4)

        if low_factors >= 2:
            fragmentation_risk *= 1.5
        elif low_factors >= 3:
            fragmentation_risk *= 2.0

        # Risk from mechanism ineffectiveness
        mechanisms = coherence_assessment['coherence_mechanisms']
        ineffective_mechanisms = sum(1 for mech in mechanisms.values() if mech < 0.3)

        fragmentation_risk += ineffective_mechanisms * 0.1

        return min(1.0, fragmentation_risk)

    def _identify_restoration_opportunities(self, coherence_assessment: Dict[str, Any]) -> List[str]:
        """Identify opportunities for coherence restoration."""
        opportunities = []

        factors = coherence_assessment['coherence_factors']

        # Factor-specific opportunities
        if factors.get('role_integration', 1.0) < 0.6:
            opportunities.append('role_integration_focus')

        if factors.get('value_consistency', 1.0) < 0.6:
            opportunities.append('value_consistency_work')

        if factors.get('behavioral_alignment', 1.0) < 0.6:
            opportunities.append('behavioral_alignment_training')

        if factors.get('self_concept_stability', 1.0) < 0.6:
            opportunities.append('self_concept_reinforcement')

        # Overall coherence opportunities
        overall_coherence = coherence_assessment['overall_coherence']

        if overall_coherence < 0.4:
            opportunities.append('comprehensive_coherence_restoration')
        elif overall_coherence < 0.6:
            opportunities.append('targeted_coherence_improvement')

        # Fragmentation prevention
        fragmentation_risk = coherence_assessment['fragmentation_risk']

        if fragmentation_risk > 0.7:
            opportunities.append('fragmentation_prevention')

        return opportunities

    def _calculate_stability_indicators(self, coherence_assessment: Dict[str, Any], actor_state: ActorState) -> Dict[str, Any]:
        """Calculate stability indicators for coherence."""
        stability_indicators = {
            'coherence_volatility': 0.0,
            'trend_direction': 'stable',
            'stability_score': 0.0,
            'resilience_level': 0.0
        }

        # Calculate coherence volatility from history
        history = self.coherence_history.get(actor_state.actor_id, [])
        if len(history) >= 3:
            coherences = [record['overall_coherence'] for record in history[-10:]]
            stability_indicators['coherence_volatility'] = np.std(coherences)

            # Trend analysis
            if len(coherences) >= 2:
                trend = np.polyfit(range(len(coherences)), coherences, 1)[0]
                if trend > 0.001:
                    stability_indicators['trend_direction'] = 'improving'
                elif trend < -0.001:
                    stability_indicators['trend_direction'] = 'declining'

        # Overall stability score
        overall_coherence = coherence_assessment['overall_coherence']
        volatility = stability_indicators['coherence_volatility']

        stability_indicators['stability_score'] = overall_coherence * (1.0 - volatility)

        # Resilience level (ability to maintain coherence under stress)
        fragmentation_risk = coherence_assessment['fragmentation_risk']
        stability_indicators['resilience_level'] = overall_coherence * (1.0 - fragmentation_risk)

        return stability_indicators

    def _generate_coherence_trajectory(self, actor_state: ActorState) -> List[Dict[str, Any]]:
        """Generate coherence trajectory for analysis."""
        history = self.coherence_history.get(actor_state.actor_id, [])

        trajectory = []
        for i, record in enumerate(history[-20:]):  # Last 20 records
            trajectory.append({
                'step': len(history) - 20 + i,
                'coherence': record['overall_coherence'],
                'factors': record['coherence_factors'],
                'timestamp': record.get('timestamp', datetime.utcnow())
            })

        return trajectory

    def apply_coherence_restoration_mechanism(self, restoration_mechanism: str, actor_state: ActorState,
                                            role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """
        Apply a coherence restoration mechanism.

        Args:
            restoration_mechanism: Type of restoration mechanism
            actor_state: Actor state
            role_states: Role states
            intensity: Restoration intensity (0.0-1.0)

        Returns:
            Restoration application results
        """
        self.performance_metrics["restoration_applications"] += 1

        restoration_results = {
            'coherence_improved': 0.0,
            'factors_affected': [],
            'stability_impact': 0.0,
            'side_effects': [],
            'effectiveness': 0.0,
            'duration': 0
        }

        if restoration_mechanism == 'role_integration_focus':
            results = self._apply_role_integration_restoration(actor_state, role_states, intensity)
        elif restoration_mechanism == 'value_consistency_work':
            results = self._apply_value_consistency_restoration(role_states, intensity)
        elif restoration_mechanism == 'behavioral_alignment_training':
            results = self._apply_behavioral_alignment_restoration(actor_state, role_states, intensity)
        elif restoration_mechanism == 'comprehensive_coherence_restoration':
            results = self._apply_comprehensive_restoration(actor_state, role_states, intensity)
        elif restoration_mechanism == 'fragmentation_prevention':
            results = self._apply_fragmentation_prevention(actor_state, role_states, intensity)
        else:
            results = {'coherence_improved': 0.0, 'effectiveness': 0.0}

        restoration_results.update(results)
        return restoration_results

    def _apply_role_integration_restoration(self, actor_state: ActorState,
                                          role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply role integration restoration."""
        # Improve role compatibility by adjusting priorities
        active_roles = [role for role in role_states.values() if role.activation_level > 0.1]

        if len(active_roles) < 2:
            return {'coherence_improved': 0.0, 'effectiveness': 0.0}

        coherence_improvement = 0.0

        # Sort by priority and adjust to create better integration
        active_roles.sort(key=lambda r: r.base_priority)

        for i in range(len(active_roles) - 1):
            role1, role2 = active_roles[i], active_roles[i + 1]

            # Reduce priority gap slightly
            priority_gap = abs(role1.base_priority - role2.base_priority)
            adjustment = priority_gap * intensity * 0.1

            if role1.base_priority < role2.base_priority:
                role1.current_priority += adjustment * 0.5
                role2.current_priority -= adjustment * 0.5
            else:
                role1.current_priority -= adjustment * 0.5
                role2.current_priority += adjustment * 0.5

            coherence_improvement += adjustment * 0.3

        # Update actor coherence
        actor_state.identity_coherence += coherence_improvement

        return {
            'coherence_improved': coherence_improvement,
            'factors_affected': ['role_integration'],
            'stability_impact': 0.1,
            'side_effects': ['temporary_role_confusion'],
            'effectiveness': 0.7,
            'duration': 5
        }

    def _apply_value_consistency_restoration(self, role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply value consistency restoration."""
        # Adjust role priorities to improve value alignment
        roles_list = list(role_states.values())
        coherence_improvement = 0.0

        # Calculate target priority distribution for better consistency
        total_activation = sum(role.activation_level for role in roles_list)
        if total_activation > 0:
            for role in roles_list:
                # Adjust priority based on activation level (more active = higher priority)
                target_priority = role.activation_level / total_activation
                priority_adjustment = (target_priority - role.base_priority) * intensity * 0.2

                role.current_priority += priority_adjustment
                role.current_priority = max(0.0, min(1.0, role.current_priority))

                coherence_improvement += abs(priority_adjustment) * 0.4

        return {
            'coherence_improved': coherence_improvement,
            'factors_affected': ['value_consistency'],
            'stability_impact': 0.15,
            'side_effects': ['value_reorientation'],
            'effectiveness': 0.6,
            'duration': 8
        }

    def _apply_behavioral_alignment_restoration(self, actor_state: ActorState,
                                              role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply behavioral alignment restoration."""
        # Adjust role activations to create better alignment
        active_roles = [role for role in role_states.values() if role.activation_level > 0.05]

        if not active_roles:
            return {'coherence_improved': 0.0, 'effectiveness': 0.0}

        # Calculate target activation distribution
        avg_activation = sum(role.activation_level for role in active_roles) / len(active_roles)

        coherence_improvement = 0.0

        for role in active_roles:
            # Move activation toward average
            activation_diff = avg_activation - role.activation_level
            adjustment = activation_diff * intensity * 0.3

            role.activation_level += adjustment
            role.activation_level = max(0.0, min(1.0, role.activation_level))

            coherence_improvement += abs(adjustment) * 0.5

        # Update actor coherence
        actor_state.identity_coherence += coherence_improvement

        return {
            'coherence_improved': coherence_improvement,
            'factors_affected': ['behavioral_alignment'],
            'stability_impact': 0.2,
            'side_effects': ['behavioral_adjustment_period'],
            'effectiveness': 0.65,
            'duration': 6
        }

    def _apply_comprehensive_restoration(self, actor_state: ActorState,
                                       role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply comprehensive coherence restoration."""
        # Combine multiple restoration approaches
        integration_results = self._apply_role_integration_restoration(actor_state, role_states, intensity * 0.4)
        consistency_results = self._apply_value_consistency_restoration(role_states, intensity * 0.3)
        alignment_results = self._apply_behavioral_alignment_restoration(actor_state, role_states, intensity * 0.3)

        total_improvement = (integration_results['coherence_improved'] +
                           consistency_results['coherence_improved'] +
                           alignment_results['coherence_improved'])

        return {
            'coherence_improved': total_improvement,
            'factors_affected': ['role_integration', 'value_consistency', 'behavioral_alignment'],
            'stability_impact': 0.25,
            'side_effects': ['comprehensive_adjustment_stress'],
            'effectiveness': 0.8,
            'duration': 12
        }

    def _apply_fragmentation_prevention(self, actor_state: ActorState,
                                      role_states: Dict[int, RoleState], intensity: float) -> Dict[str, Any]:
        """Apply fragmentation prevention measures."""
        self.performance_metrics["fragmentation_preventions"] += 1

        # Strengthen core identity elements
        coherence_boost = (1.0 - actor_state.identity_coherence) * intensity * 0.5

        # Reduce role conflicts by stabilizing activations
        for role in role_states.values():
            if role.activation_level > 0.8:
                # Prevent over-activation that can lead to fragmentation
                stabilization = (role.activation_level - 0.7) * intensity * 0.2
                role.activation_level -= stabilization

        actor_state.identity_coherence += coherence_boost

        return {
            'coherence_improved': coherence_boost,
            'factors_affected': ['self_concept_stability'],
            'stability_impact': 0.3,
            'side_effects': ['reduced_flexibility'],
            'effectiveness': 0.75,
            'duration': 10
        }

    def synthesize_roles(self, actor_state: ActorState, conflicting_roles: List[RoleState],
                        synthesis_intensity: float) -> Dict[str, Any]:
        """
        Synthesize conflicting roles into more coherent identity structure.

        Args:
            actor_state: Actor state
            conflicting_roles: Roles to synthesize
            synthesis_intensity: Intensity of synthesis (0.0-1.0)

        Returns:
            Synthesis results
        """
        self.performance_metrics["synthesis_operations"] += 1

        synthesis_results = {
            'synthesis_success': False,
            'coherence_gain': 0.0,
            'role_modifications': {},
            'integration_level': 0.0,
            'stability_change': 0.0
        }

        if len(conflicting_roles) < 2:
            return synthesis_results

        # Calculate synthesis potential
        synthesis_potential = self._calculate_synthesis_potential(conflicting_roles)

        if synthesis_potential < 0.3:
            return synthesis_results

        # Perform synthesis
        synthesis_results['synthesis_success'] = True

        # Create integrated role characteristics
        avg_priority = np.mean([role.base_priority for role in conflicting_roles])
        avg_stability = np.mean([role.stability_index for role in conflicting_roles])

        # Apply synthesis to roles
        coherence_gain = 0.0

        for role in conflicting_roles:
            # Move role characteristics toward integrated values
            priority_adjustment = (avg_priority - role.base_priority) * synthesis_intensity * 0.3
            role.current_priority += priority_adjustment

            stability_boost = (avg_stability - role.stability_index) * synthesis_intensity * 0.2
            role.stability_index += stability_boost

            synthesis_results['role_modifications'][role.role_id] = {
                'priority_change': priority_adjustment,
                'stability_change': stability_boost
            }

            coherence_gain += abs(priority_adjustment) * 0.4 + stability_boost * 0.6

        # Update actor coherence
        actor_state.identity_coherence += coherence_gain

        synthesis_results['coherence_gain'] = coherence_gain
        synthesis_results['integration_level'] = synthesis_potential * synthesis_intensity
        synthesis_results['stability_change'] = coherence_gain * 0.3

        return synthesis_results

    def _calculate_synthesis_potential(self, roles: List[RoleState]) -> float:
        """Calculate potential for role synthesis."""
        if len(roles) < 2:
            return 0.0

        # Synthesis potential based on similarity and current conflicts
        priorities = [role.base_priority for role in roles]
        priority_range = max(priorities) - min(priorities)

        # Lower priority differences = higher synthesis potential
        similarity_factor = 1.0 - min(1.0, priority_range * 2.0)

        # Lower conflict levels = higher synthesis potential
        conflict_factor = 1.0 - np.mean([role.conflict_count for role in roles]) * 0.1
        conflict_factor = max(0.0, conflict_factor)

        # Stability factor
        stability_factor = np.mean([role.stability_index for role in roles])

        synthesis_potential = (similarity_factor * 0.4 + conflict_factor * 0.4 + stability_factor * 0.2)

        return synthesis_potential

    def monitor_coherence_evolution(self, actor_state: ActorState, time_window: int = 30) -> Dict[str, Any]:
        """
        Monitor coherence evolution over time.

        Args:
            actor_state: Actor state
            time_window: Time window for analysis

        Returns:
            Coherence evolution analysis
        """
        history = self.coherence_history.get(actor_state.actor_id, [])

        if len(history) < 2:
            return {'analysis': 'insufficient_history'}

        recent_history = history[-time_window:] if len(history) > time_window else history

        evolution_analysis = {
            'coherence_trend': 'stable',
            'fragmentation_events': [],
            'restoration_periods': [],
            'coherence_volatility': 0.0,
            'long_term_stability': 0.0
        }

        # Calculate trend
        coherences = [record['overall_coherence'] for record in recent_history]
        if len(coherences) >= 2:
            trend = np.polyfit(range(len(coherences)), coherences, 1)[0]

            if trend > 0.001:
                evolution_analysis['coherence_trend'] = 'improving'
            elif trend < -0.001:
                evolution_analysis['coherence_trend'] = 'declining'

        # Calculate volatility
        evolution_analysis['coherence_volatility'] = np.std(coherences)

        # Identify fragmentation events (sudden coherence drops)
        for i in range(1, len(coherences)):
            coherence_drop = coherences[i-1] - coherences[i]
            if coherence_drop > 0.2:  # Significant drop
                evolution_analysis['fragmentation_events'].append({
                    'step': i,
                    'drop_magnitude': coherence_drop,
                    'from_coherence': coherences[i-1],
                    'to_coherence': coherences[i]
                })

        # Identify restoration periods (sustained improvement)
        improvement_periods = []
        current_improvement = 0

        for i in range(1, len(coherences)):
            if coherences[i] > coherences[i-1]:
                current_improvement += 1
            else:
                if current_improvement >= 3:  # At least 3 consecutive improvements
                    improvement_periods.append({
                        'start_step': i - current_improvement,
                        'end_step': i - 1,
                        'duration': current_improvement,
                        'total_improvement': coherences[i-1] - coherences[i - current_improvement]
                    })
                current_improvement = 0

        evolution_analysis['restoration_periods'] = improvement_periods

        # Long-term stability (coefficient of variation over entire history)
        if history:
            all_coherences = [record['overall_coherence'] for record in history]
            evolution_analysis['long_term_stability'] = np.mean(all_coherences) / (np.std(all_coherences) + 0.001)

        return evolution_analysis

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
