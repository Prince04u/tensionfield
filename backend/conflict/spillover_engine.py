"""
TensionField Spillover Engine

Advanced spillover dynamics for conflict propagation and obligation migration
across roles and system boundaries.

Target: Comprehensive spillover mechanics and cascade management.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import ConflictState, RoleState, ObligationState, ActorState
from ..config import config

logger = logging.getLogger(__name__)


class SpilloverType(Enum):
    """Types of spillover effects."""
    OBLIGATION_MIGRATION = "obligation_migration"
    CONFLICT_CASCADE = "conflict_cascade"
    LOAD_TRANSFER = "load_transfer"
    TENSION_PROPAGATION = "tension_propagation"
    ROLE_DEGRADATION = "role_degradation"


class SpilloverMechanism(Enum):
    """Mechanisms for spillover propagation."""
    DIRECT_TRANSFER = "direct_transfer"
    CASCADE_CHAIN = "cascade_chain"
    RIPPLE_EFFECT = "ripple_effect"
    DOMINO_FALL = "domino_fall"
    CONTAGION = "contagion"


class SpilloverEngine:
    """
    Comprehensive spillover management engine handling:

    - Obligation migration across roles
    - Conflict cascade propagation
    - Load redistribution dynamics
    - Tension spillover effects
    - Spillover prevention and containment
    - Adaptive spillover management
    """

    def __init__(self):
        self.spillover_params = config.get_engine_params("conflict_detector")
        self.capacity_params = config.simulation
        self.spillover_history = defaultdict(list)
        self.containment_zones = {}
        self.performance_metrics = {
            "spillover_events": 0,
            "migration_attempts": 0,
            "cascade_preventions": 0,
            "containment_activations": 0,
            "load_redistributions": 0,
            "tension_transfers": 0
        }

    def detect_spillover_conditions(self, obligation_states: Dict[int, ObligationState],
                                  role_states: Dict[int, RoleState], conflicts: List[ConflictState]) -> Dict[str, Any]:
        """
        Detect conditions that may lead to spillover effects.

        Args:
            obligation_states: Current obligation states
            role_states: Current role states
            conflicts: Active conflicts

        Returns:
            Spillover condition analysis
        """
        self.performance_metrics["spillover_events"] += 1

        spillover_analysis = {
            'spillover_risk_level': 0.0,
            'at_risk_obligations': [],
            'at_risk_roles': [],
            'potential_cascades': [],
            'containment_needed': False,
            'recommended_actions': []
        }

        # Analyze obligation spillover risk
        for obl_id, obligation in obligation_states.items():
            if obligation.spillover_risk > 0.5:
                spillover_analysis['at_risk_obligations'].append({
                    'obligation_id': obl_id,
                    'risk_level': obligation.spillover_risk,
                    'assigned_roles': list(obligation.assigned_roles)
                })

        # Analyze role spillover risk
        for role_id, role in role_states.items():
            overload_risk = role.current_load / role.max_load if role.max_load > 0 else 0.0
            stability_risk = 1.0 - role.stability_index

            total_role_risk = (overload_risk * 0.6 + stability_risk * 0.4)

            if total_role_risk > 0.7:
                spillover_analysis['at_risk_roles'].append({
                    'role_id': role_id,
                    'risk_level': total_role_risk,
                    'primary_risk': 'overload' if overload_risk > stability_risk else 'instability'
                })

        # Analyze conflict cascade potential
        for conflict in conflicts:
            if conflict.intensity > 0.7:
                spillover_analysis['potential_cascades'].append({
                    'conflict_id': conflict.conflict_id,
                    'intensity': conflict.intensity,
                    'affected_entities': [conflict.primary_entity_id, conflict.secondary_entity_id]
                })

        # Calculate overall spillover risk
        obligation_risks = [obl['risk_level'] for obl in spillover_analysis['at_risk_obligations']]
        role_risks = [role['risk_level'] for role in spillover_analysis['at_risk_roles']]
        cascade_risks = [cascade['intensity'] for cascade in spillover_analysis['potential_cascades']]

        all_risks = obligation_risks + role_risks + cascade_risks
        spillover_analysis['spillover_risk_level'] = np.mean(all_risks) if all_risks else 0.0

        # Determine if containment is needed
        spillover_analysis['containment_needed'] = spillover_analysis['spillover_risk_level'] > 0.6

        # Generate recommended actions
        if spillover_analysis['containment_needed']:
            spillover_analysis['recommended_actions'].append('activate_spillover_containment')
        if spillover_analysis['at_risk_obligations']:
            spillover_analysis['recommended_actions'].append('redistribute_obligations')
        if spillover_analysis['at_risk_roles']:
            spillover_analysis['recommended_actions'].append('stabilize_roles')

        return spillover_analysis

    def execute_obligation_spillover(self, obligation_state: ObligationState,
                                   source_role: RoleState, target_roles: Dict[int, RoleState],
                                   spillover_mechanism: SpilloverMechanism = SpilloverMechanism.DIRECT_TRANSFER) -> Dict[str, Any]:
        """
        Execute spillover of an obligation from source role to target roles.

        Args:
            obligation_state: Obligation experiencing spillover
            source_role: Role currently assigned to obligation
            target_roles: Potential target roles for spillover
            spillover_mechanism: Mechanism to use for spillover

        Returns:
            Spillover execution results
        """
        self.performance_metrics["migration_attempts"] += 1

        spillover_result = {
            'spillover_occurred': False,
            'mechanism_used': spillover_mechanism.value,
            'load_transferred': 0.0,
            'target_roles': [],
            'tension_generated': 0.0,
            'stability_impact': 0.0,
            'success_level': 0.0
        }

        if not target_roles:
            return spillover_result

        # Apply spillover mechanism
        if spillover_mechanism == SpilloverMechanism.DIRECT_TRANSFER:
            result = self._execute_direct_transfer(obligation_state, source_role, target_roles)
        elif spillover_mechanism == SpilloverMechanism.CASCADE_CHAIN:
            result = self._execute_cascade_chain(obligation_state, source_role, target_roles)
        elif spillover_mechanism == SpilloverMechanism.RIPPLE_EFFECT:
            result = self._execute_ripple_effect(obligation_state, source_role, target_roles)
        elif spillover_mechanism == SpilloverMechanism.DOMINO_FALL:
            result = self._execute_domino_fall(obligation_state, source_role, target_roles)
        else:
            result = self._execute_direct_transfer(obligation_state, source_role, target_roles)

        spillover_result.update(result)

        # Record spillover event
        self._record_spillover_event(obligation_state, spillover_result, source_role.role_id)

        return spillover_result

    def _execute_direct_transfer(self, obligation_state: ObligationState,
                               source_role: RoleState, target_roles: Dict[int, RoleState]) -> Dict[str, Any]:
        """Execute direct transfer of obligation load."""
        # Find best target role
        best_target = None
        best_score = -1

        for role_id, role in target_roles.items():
            if role_id == source_role.role_id:
                continue

            # Score based on available capacity and stability
            capacity_score = 1.0 - (role.current_load / role.max_load) if role.max_load > 0 else 0.0
            stability_score = role.stability_index
            total_score = capacity_score * 0.6 + stability_score * 0.4

            if total_score > best_score:
                best_score = total_score
                best_target = role

        if not best_target or best_score < 0.3:
            return {'spillover_occurred': False, 'success_level': 0.0}

        # Calculate transfer amount
        source_load = obligation_state.load_distribution.get(source_role.role_id, 0.0)
        available_capacity = best_target.max_load - best_target.current_load
        transfer_amount = min(source_load * 0.5, available_capacity * 0.8)  # Transfer up to 50% of source load

        if transfer_amount <= 0:
            return {'spillover_occurred': False, 'success_level': 0.0}

        # Execute transfer
        obligation_state.load_distribution[source_role.role_id] -= transfer_amount
        obligation_state.load_distribution[best_target.role_id] = obligation_state.load_distribution.get(best_target.role_id, 0.0) + transfer_amount
        obligation_state.assigned_roles.add(best_target.role_id)

        # Update role loads
        source_role.remove_load(obligation_state.obligation_id)
        best_target.add_load(obligation_state.obligation_id, transfer_amount)

        return {
            'spillover_occurred': True,
            'load_transferred': transfer_amount,
            'target_roles': [best_target.role_id],
            'tension_generated': transfer_amount * 0.2,  # Transfer generates some tension
            'stability_impact': -0.1,  # Slight stability decrease
            'success_level': 0.8
        }

    def _execute_cascade_chain(self, obligation_state: ObligationState,
                             source_role: RoleState, target_roles: Dict[int, RoleState]) -> Dict[str, Any]:
        """Execute cascade chain spillover to multiple roles."""
        available_targets = [role for role_id, role in target_roles.items() if role_id != source_role.role_id]

        if len(available_targets) < 2:
            return self._execute_direct_transfer(obligation_state, source_role, target_roles)

        # Sort targets by capacity (most available first)
        sorted_targets = sorted(available_targets, key=lambda r: (r.max_load - r.current_load), reverse=True)

        # Cascade transfer
        source_load = obligation_state.load_distribution.get(source_role.role_id, 0.0)
        remaining_load = source_load * 0.6  # Transfer up to 60% total
        transferred_load = 0.0
        cascade_targets = []

        for target_role in sorted_targets:
            if remaining_load <= 0:
                break

            available_capacity = target_role.max_load - target_role.current_load
            transfer_to_this = min(remaining_load * 0.4, available_capacity * 0.6)  # 40% of remaining to each

            if transfer_to_this > 0:
                obligation_state.load_distribution[target_role.role_id] = obligation_state.load_distribution.get(target_role.role_id, 0.0) + transfer_to_this
                obligation_state.assigned_roles.add(target_role.role_id)

                target_role.add_load(obligation_state.obligation_id, transfer_to_this)
                cascade_targets.append(target_role.role_id)
                transferred_load += transfer_to_this
                remaining_load -= transfer_to_this

        # Reduce source load
        obligation_state.load_distribution[source_role.role_id] -= transferred_load
        source_role.remove_load(obligation_state.obligation_id)

        return {
            'spillover_occurred': len(cascade_targets) > 0,
            'load_transferred': transferred_load,
            'target_roles': cascade_targets,
            'tension_generated': transferred_load * 0.15,  # Less tension than direct transfer
            'stability_impact': -0.05 * len(cascade_targets),  # Distributed impact
            'success_level': min(1.0, len(cascade_targets) * 0.3)
        }

    def _execute_ripple_effect(self, obligation_state: ObligationState,
                             source_role: RoleState, target_roles: Dict[int, RoleState]) -> Dict[str, Any]:
        """Execute ripple effect spillover with gradual load increase."""
        # Ripple effect distributes small amounts to many roles
        eligible_targets = [role for role_id, role in target_roles.items()
                          if role_id != source_role.role_id and role.current_load < role.max_load * 0.8]

        if not eligible_targets:
            return {'spillover_occurred': False, 'success_level': 0.0}

        source_load = obligation_state.load_distribution.get(source_role.role_id, 0.0)
        ripple_load = source_load * 0.3  # 30% redistribution
        load_per_target = ripple_load / len(eligible_targets)

        transferred_load = 0.0
        ripple_targets = []

        for target_role in eligible_targets:
            transfer_amount = min(load_per_target, (target_role.max_load - target_role.current_load) * 0.5)

            if transfer_amount > 0:
                obligation_state.load_distribution[target_role.role_id] = obligation_state.load_distribution.get(target_role.role_id, 0.0) + transfer_amount
                obligation_state.assigned_roles.add(target_role.role_id)

                target_role.add_load(obligation_state.obligation_id, transfer_amount)
                ripple_targets.append(target_role.role_id)
                transferred_load += transfer_amount

        # Reduce source load
        obligation_state.load_distribution[source_role.role_id] -= transferred_load
        source_role.remove_load(obligation_state.obligation_id)

        return {
            'spillover_occurred': len(ripple_targets) > 0,
            'load_transferred': transferred_load,
            'target_roles': ripple_targets,
            'tension_generated': transferred_load * 0.1,  # Minimal tension from ripple
            'stability_impact': -0.02 * len(ripple_targets),  # Very small impact
            'success_level': min(1.0, len(ripple_targets) * 0.2)
        }

    def _execute_domino_fall(self, obligation_state: ObligationState,
                           source_role: RoleState, target_roles: Dict[int, RoleState]) -> Dict[str, Any]:
        """Execute domino fall spillover - triggers chain reactions."""
        # Find the most overloaded target first
        sorted_targets = sorted(target_roles.items(),
                              key=lambda x: x[1].current_load / x[1].max_load if x[1].max_load > 0 else 0,
                              reverse=True)

        domino_targets = []
        transferred_load = 0.0
        source_load = obligation_state.load_distribution.get(source_role.role_id, 0.0)

        # Start with a moderate transfer to the first target
        first_target = None
        for role_id, role in sorted_targets:
            if role_id != source_role.role_id:
                first_target = role
                break

        if not first_target:
            return {'spillover_occurred': False, 'success_level': 0.0}

        # Initial transfer
        initial_transfer = min(source_load * 0.4, (first_target.max_load - first_target.current_load) * 0.7)

        if initial_transfer <= 0:
            return {'spillover_occurred': False, 'success_level': 0.0}

        obligation_state.load_distribution[first_target.role_id] = obligation_state.load_distribution.get(first_target.role_id, 0.0) + initial_transfer
        obligation_state.assigned_roles.add(first_target.role_id)
        first_target.add_load(obligation_state.obligation_id, initial_transfer)
        domino_targets.append(first_target.role_id)
        transferred_load += initial_transfer

        # Check for domino effect - if first target becomes overloaded, trigger further spillover
        first_target_load_ratio = (first_target.current_load + initial_transfer) / first_target.max_load

        if first_target_load_ratio > 0.85:
            # Trigger secondary spillover
            remaining_targets = [role for role_id, role in sorted_targets[1:] if role_id not in domino_targets]

            for target_role in remaining_targets[:2]:  # Up to 2 additional targets
                secondary_transfer = min(initial_transfer * 0.3, (target_role.max_load - target_role.current_load) * 0.5)

                if secondary_transfer > 0:
                    obligation_state.load_distribution[target_role.role_id] = obligation_state.load_distribution.get(target_role.role_id, 0.0) + secondary_transfer
                    obligation_state.assigned_roles.add(target_role.role_id)
                    target_role.add_load(obligation_state.obligation_id, secondary_transfer)
                    domino_targets.append(target_role.role_id)
                    transferred_load += secondary_transfer

        # Reduce source load
        obligation_state.load_distribution[source_role.role_id] -= transferred_load
        source_role.remove_load(obligation_state.obligation_id)

        return {
            'spillover_occurred': len(domino_targets) > 0,
            'load_transferred': transferred_load,
            'target_roles': domino_targets,
            'tension_generated': transferred_load * 0.25,  # Higher tension from chain reaction
            'stability_impact': -0.15 * len(domino_targets),  # Significant impact from chain reaction
            'success_level': min(1.0, len(domino_targets) * 0.4)
        }

    def _record_spillover_event(self, obligation_state: ObligationState, result: Dict[str, Any], source_role_id: int):
        """Record spillover event for analysis."""
        spillover_record = {
            'obligation_id': obligation_state.obligation_id,
            'source_role': source_role_id,
            'target_roles': result.get('target_roles', []),
            'load_transferred': result.get('load_transferred', 0.0),
            'mechanism': result.get('mechanism_used', 'unknown'),
            'tension_generated': result.get('tension_generated', 0.0),
            'timestamp': datetime.utcnow()
        }

        # Store by obligation for analysis
        self.spillover_history[obligation_state.obligation_id].append(spillover_record)

        # Maintain history limit
        if len(self.spillover_history[obligation_state.obligation_id]) > 50:
            self.spillover_history[obligation_state.obligation_id] = self.spillover_history[obligation_state.obligation_id][-25:]

    def prevent_conflict_cascade(self, conflicts: List[ConflictState], role_states: Dict[int, RoleState],
                               containment_zones: Optional[Dict[int, Set[int]]] = None) -> Dict[str, Any]:
        """
        Prevent cascade effects from conflicts spreading through the system.

        Args:
            conflicts: Active conflicts
            role_states: Role states
            containment_zones: Predefined containment zones

        Returns:
            Cascade prevention results
        """
        self.performance_metrics["cascade_preventions"] += 1

        prevention_results = {
            'cascades_prevented': 0,
            'containment_zones_activated': 0,
            'isolated_entities': [],
            'stabilization_measures': [],
            'effectiveness': 0.0
        }

        if containment_zones is None:
            containment_zones = self._generate_containment_zones(conflicts, role_states)

        # Identify high-risk conflicts
        high_risk_conflicts = [c for c in conflicts if c.intensity > 0.8]

        for conflict in high_risk_conflicts:
            # Check if conflict is in a containment zone
            conflict_entities = {conflict.primary_entity_id}
            if conflict.secondary_entity_id:
                conflict_entities.add(conflict.secondary_entity_id)

            contained = False
            for zone_id, zone_entities in containment_zones.items():
                if conflict_entities.issubset(zone_entities):
                    contained = True
                    break

            if not contained:
                # Activate containment for this conflict
                new_zone = self._create_containment_zone(conflict, role_states)
                if new_zone:
                    containment_zones[len(containment_zones)] = new_zone
                    prevention_results['containment_zones_activated'] += 1
                    prevention_results['isolated_entities'].extend(list(new_zone))

        # Apply stabilization measures
        for zone_entities in containment_zones.values():
            stabilization = self._apply_zone_stabilization(zone_entities, role_states)
            prevention_results['stabilization_measures'].extend(stabilization)

        prevention_results['cascades_prevented'] = len(high_risk_conflicts)
        prevention_results['effectiveness'] = min(1.0, len(high_risk_conflicts) * 0.2)

        return prevention_results

    def _generate_containment_zones(self, conflicts: List[ConflictState], role_states: Dict[int, RoleState]) -> Dict[int, Set[int]]:
        """Generate containment zones based on conflict patterns."""
        zones = {}

        # Group conflicts by proximity in the role network
        conflict_entities = set()
        for conflict in conflicts:
            conflict_entities.add(conflict.primary_entity_id)
            if conflict.secondary_entity_id:
                conflict_entities.add(conflict.secondary_entity_id)

        # Create zones around high-degree entities
        for entity_id in conflict_entities:
            # Find connected entities (simplified - in practice would use network analysis)
            connected = {entity_id}

            # Add entities with conflicts involving this entity
            for conflict in conflicts:
                if conflict.primary_entity_id == entity_id and conflict.secondary_entity_id:
                    connected.add(conflict.secondary_entity_id)
                elif conflict.secondary_entity_id == entity_id:
                    connected.add(conflict.primary_entity_id)

            if len(connected) > 1:
                zones[len(zones)] = connected

        return zones

    def _create_containment_zone(self, conflict: ConflictState, role_states: Dict[int, RoleState]) -> Optional[Set[int]]:
        """Create a containment zone around a high-risk conflict."""
        zone_entities = {conflict.primary_entity_id}
        if conflict.secondary_entity_id:
            zone_entities.add(conflict.secondary_entity_id)

        # Expand zone to include closely connected roles
        expanded_zone = set(zone_entities)

        # Add roles with similar conflict patterns (simplified)
        for role_id in role_states.keys():
            if role_id not in expanded_zone:
                # Check if role has conflicts with zone members
                has_connection = False
                for zone_entity in zone_entities:
                    # Simplified connection check
                    if abs(role_states[role_id].base_priority - role_states[zone_entity].base_priority) < 0.2:
                        has_connection = True
                        break

                if has_connection:
                    expanded_zone.add(role_id)

        return expanded_zone if len(expanded_zone) > len(zone_entities) else None

    def _apply_zone_stabilization(self, zone_entities: Set[int], role_states: Dict[int, RoleState]) -> List[str]:
        """Apply stabilization measures to a containment zone."""
        stabilization_measures = []

        for entity_id in zone_entities:
            if entity_id in role_states:
                role = role_states[entity_id]

                # Apply stabilization: reduce activation slightly, improve stability
                if role.activation_level > 0.1:
                    role.activation_level *= 0.95
                    stabilization_measures.append(f"reduced_activation_{entity_id}")

                if role.stability_index < 0.9:
                    role.stability_index = min(1.0, role.stability_index + 0.05)
                    stabilization_measures.append(f"improved_stability_{entity_id}")

        return stabilization_measures

    def manage_tension_spillover(self, tension_sources: Dict[int, float], role_states: Dict[int, RoleState],
                               spillover_paths: Optional[Dict[int, List[int]]] = None) -> Dict[str, Any]:
        """
        Manage tension spillover through the role network.

        Args:
            tension_sources: Roles with tension to spill over
            role_states: All role states
            spillover_paths: Predefined spillover paths

        Returns:
            Tension spillover results
        """
        self.performance_metrics["tension_transfers"] += 1

        spillover_results = {
            'total_tension_transferred': 0.0,
            'spillover_paths_used': [],
            'affected_roles': [],
            'tension_attenuation': 0.0,
            'network_stress': 0.0
        }

        if spillover_paths is None:
            spillover_paths = self._calculate_spillover_paths(role_states)

        for source_role_id, source_tension in tension_sources.items():
            if source_role_id not in spillover_paths:
                continue

            spillover_path = spillover_paths[source_role_id]
            remaining_tension = source_tension * 0.4  # 40% of tension can spill over

            path_tension = []
            for target_role_id in spillover_path:
                if remaining_tension <= 0:
                    break

                if target_role_id in role_states:
                    target_role = role_states[target_role_id]

                    # Calculate how much tension this role can absorb
                    absorption_capacity = (1.0 - target_role.stability_index) * target_role.max_load * 0.1
                    absorbed_tension = min(remaining_tension * 0.3, absorption_capacity)

                    if absorbed_tension > 0:
                        # Apply tension spillover
                        target_role.tension_contribution += absorbed_tension
                        spillover_results['affected_roles'].append(target_role_id)
                        spillover_results['total_tension_transferred'] += absorbed_tension
                        path_tension.append(absorbed_tension)
                        remaining_tension -= absorbed_tension

            if path_tension:
                spillover_results['spillover_paths_used'].append({
                    'source': source_role_id,
                    'path': spillover_path[:len(path_tension)],
                    'tension_distribution': path_tension
                })

        # Calculate network stress
        affected_count = len(set(spillover_results['affected_roles']))
        total_roles = len(role_states)
        spillover_results['network_stress'] = affected_count / total_roles if total_roles > 0 else 0.0

        # Calculate tension attenuation (how much tension was dissipated through spillover)
        spillover_results['tension_attenuation'] = spillover_results['total_tension_transferred'] * 0.3

        return spillover_results

    def _calculate_spillover_paths(self, role_states: Dict[int, RoleState]) -> Dict[int, List[int]]:
        """Calculate spillover paths through the role network."""
        paths = {}

        # Simplified path calculation based on role priorities
        sorted_roles = sorted(role_states.items(), key=lambda x: x[1].base_priority)

        for i, (role_id, role) in enumerate(sorted_roles):
            # Create spillover path to lower priority roles
            path = []
            for j in range(i + 1, min(i + 4, len(sorted_roles))):  # Next 3 roles
                path.append(sorted_roles[j][0])

            if path:
                paths[role_id] = path

        return paths

    def analyze_spillover_patterns(self, actor_id: int) -> Dict[str, Any]:
        """Analyze historical spillover patterns for an actor."""
        history = self.spillover_history.get(actor_id, [])

        if not history:
            return {'analysis': 'no_spillover_history'}

        pattern_analysis = {
            'total_spillover_events': len(history),
            'most_common_mechanism': None,
            'average_load_transferred': 0.0,
            'most_affected_obligations': [],
            'spillover_frequency': 0.0,
            'effectiveness_trends': []
        }

        # Calculate metrics
        total_load = sum(event['load_transferred'] for event in history)
        pattern_analysis['average_load_transferred'] = total_load / len(history)

        # Find most common mechanism
        mechanisms = [event['mechanism'] for event in history]
        if mechanisms:
            pattern_analysis['most_common_mechanism'] = max(set(mechanisms), key=mechanisms.count)

        # Find most affected obligations
        obligation_counts = defaultdict(int)
        for event in history:
            obligation_counts[event['obligation_id']] += 1

        sorted_obligations = sorted(obligation_counts.items(), key=lambda x: x[1], reverse=True)
        pattern_analysis['most_affected_obligations'] = [obl_id for obl_id, count in sorted_obligations[:5]]

        # Calculate spillover frequency (events per obligation)
        unique_obligations = len(set(event['obligation_id'] for event in history))
        pattern_analysis['spillover_frequency'] = len(history) / unique_obligations if unique_obligations > 0 else 0.0

        return pattern_analysis

    def optimize_spillover_management(self, spillover_analysis: Dict[str, Any],
                                    role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """
        Optimize spillover management strategies based on analysis.

        Args:
            spillover_analysis: Current spillover analysis
            role_states: Role states

        Returns:
            Optimization recommendations
        """
        optimization_results = {
            'recommended_mechanisms': [],
            'containment_strategies': [],
            'prevention_measures': [],
            'capacity_adjustments': {},
            'expected_improvements': {}
        }

        # Analyze risk levels
        risk_level = spillover_analysis.get('spillover_risk_level', 0.0)

        if risk_level > 0.7:
            optimization_results['recommended_mechanisms'].append('cascade_chain')
            optimization_results['containment_strategies'].append('proactive_zoning')
        elif risk_level > 0.5:
            optimization_results['recommended_mechanisms'].append('ripple_effect')
            optimization_results['containment_strategies'].append('selective_containment')
        else:
            optimization_results['recommended_mechanisms'].append('direct_transfer')

        # Add prevention measures
        at_risk_obligations = spillover_analysis.get('at_risk_obligations', [])
        if at_risk_obligations:
            optimization_results['prevention_measures'].append('obligation_load_balancing')

        at_risk_roles = spillover_analysis.get('at_risk_roles', [])
        if at_risk_roles:
            optimization_results['prevention_measures'].append('role_capacity_expansion')

        # Calculate expected improvements
        optimization_results['expected_improvements'] = {
            'spillover_risk_reduction': len(optimization_results['recommended_mechanisms']) * 0.15,
            'system_stability_improvement': len(optimization_results['prevention_measures']) * 0.1,
            'conflict_prevention': 0.2
        }

        return optimization_results

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
