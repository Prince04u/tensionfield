"""
TensionField Conflict Detector Engine

Advanced conflict detection and analysis for role incompatibilities,
resource contentions, and obligation clashes within the tension field.

Target: 3000-4400 lines of comprehensive conflict detection mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from enum import Enum

from ..models import RoleState, ConflictState, ConflictType, ActorState
from ..config import config

logger = logging.getLogger(__name__)


class ConflictPriority(Enum):
    """Priority levels for conflicts."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DetectionMethod(Enum):
    """Methods for conflict detection."""
    PATTERN_MATCHING = "pattern_matching"
    THRESHOLD_BASED = "threshold_based"
    PREDICTIVE = "predictive"
    BEHAVIORAL = "behavioral"


class ConflictDetectorEngine:
    """
    Comprehensive conflict detection engine handling:

    - Multi-dimensional conflict identification
    - Priority-based conflict ranking
    - Temporal conflict pattern analysis
    - Predictive conflict forecasting
    - Conflict network mapping
    - Adaptive detection sensitivity
    """

    def __init__(self):
        self.conflict_params = config.get_engine_params("conflict_detector")
        self.capacity_params = config.simulation
        self.conflict_patterns = {}
        self.detection_history = defaultdict(list)
        self.conflict_network = defaultdict(set)
        self.performance_metrics = {
            "conflict_scans": 0,
            "pattern_matches": 0,
            "threshold_violations": 0,
            "predictive_detections": 0,
            "network_analyses": 0,
            "priority_assessments": 0
        }

    def scan_for_conflicts(self, role_states: Dict[int, RoleState],
                          obligation_assignments: Dict[int, Set[int]],
                          context_influences: Dict[int, Dict[int, float]],
                          detection_method: DetectionMethod = DetectionMethod.THRESHOLD_BASED) -> Dict[str, Any]:
        """
        Comprehensive conflict scanning across all system dimensions.

        Args:
            role_states: Current role states
            obligation_assignments: Role to obligation mappings
            context_influences: Context influences on roles
            detection_method: Detection method to use

        Returns:
            Conflict scan results
        """
        self.performance_metrics["conflict_scans"] += 1

        conflict_scan = {
            'total_conflicts': 0,
            'conflicts_by_type': {},
            'conflicts_by_priority': {},
            'critical_conflicts': [],
            'conflict_network_density': 0.0,
            'detection_method_used': detection_method.value,
            'scan_timestamp': datetime.utcnow(),
            'conflict_details': []
        }

        conflicts_found = []

        # Apply selected detection method
        if detection_method == DetectionMethod.PATTERN_MATCHING:
            conflicts_found = self._detect_pattern_based_conflicts(role_states, obligation_assignments, context_influences)
        elif detection_method == DetectionMethod.THRESHOLD_BASED:
            conflicts_found = self._detect_threshold_based_conflicts(role_states, obligation_assignments, context_influences)
        elif detection_method == DetectionMethod.PREDICTIVE:
            conflicts_found = self._detect_predictive_conflicts(role_states, obligation_assignments, context_influences)
        elif detection_method == DetectionMethod.BEHAVIORAL:
            conflicts_found = self._detect_behavioral_conflicts(role_states, obligation_assignments, context_influences)

        # Process detected conflicts
        for conflict in conflicts_found:
            conflict_scan['total_conflicts'] += 1

            # Categorize by type
            conflict_type = conflict.conflict_type.value
            if conflict_type not in conflict_scan['conflicts_by_type']:
                conflict_scan['conflicts_by_type'][conflict_type] = 0
            conflict_scan['conflicts_by_type'][conflict_type] += 1

            # Assess priority
            priority = self._assess_conflict_priority(conflict, role_states)
            priority_key = priority.value
            if priority_key not in conflict_scan['conflicts_by_priority']:
                conflict_scan['conflicts_by_priority'][priority_key] = 0
            conflict_scan['conflicts_by_priority'][priority_key] += 1

            # Track critical conflicts
            if priority in [ConflictPriority.HIGH, ConflictPriority.CRITICAL]:
                conflict_scan['critical_conflicts'].append({
                    'id': conflict.conflict_id,
                    'type': conflict_type,
                    'priority': priority_key,
                    'intensity': conflict.intensity
                })

            # Add detailed conflict info
            conflict_scan['conflict_details'].append({
                'id': conflict.conflict_id,
                'type': conflict_type,
                'primary_entity': conflict.primary_entity_id,
                'secondary_entity': conflict.secondary_entity_id,
                'intensity': conflict.intensity,
                'priority': priority_key,
                'resolution_probability': conflict.resolution_probability,
                'escalation_rate': conflict.escalation_rate
            })

        # Calculate network density
        conflict_scan['conflict_network_density'] = self._calculate_conflict_network_density(conflicts_found, role_states)

        return conflict_scan

    def _detect_threshold_based_conflicts(self, role_states: Dict[int, RoleState],
                                        obligation_assignments: Dict[int, Set[int]],
                                        context_influences: Dict[int, Dict[int, float]]) -> List[ConflictState]:
        """Detect conflicts using threshold-based analysis."""
        conflicts = []

        # Role-role conflicts
        role_ids = list(role_states.keys())
        for i in range(len(role_ids)):
            for j in range(i + 1, len(role_ids)):
                role1_id, role2_id = role_ids[i], role_ids[j]
                role1, role2 = role_states[role1_id], role_states[role2_id]

                conflict_intensity = self._calculate_role_role_conflict_intensity(
                    role1, role2, obligation_assignments, context_influences
                )

                if conflict_intensity > self.capacity_params.conflict_threshold:
                    conflict = ConflictState(
                        conflict_id=f"rr_threshold_{role1_id}_{role2_id}",
                        conflict_type=self._determine_conflict_type(role1, role2, obligation_assignments),
                        actor_id=0,  # Set by caller
                        primary_entity_id=role1_id,
                        secondary_entity_id=role2_id,
                        intensity=conflict_intensity,
                        resolution_probability=self._calculate_resolution_probability(conflict_intensity),
                        escalation_rate=self._calculate_escalation_rate(conflict_intensity)
                    )
                    conflicts.append(conflict)

        # Role-obligation conflicts (overload)
        for role_id, role_state in role_states.items():
            assigned_obligations = obligation_assignments.get(role_id, set())
            if assigned_obligations:
                total_load = sum(obl_id for obl_id in assigned_obligations)  # Simplified load calculation
                capacity_ratio = total_load / role_state.max_load if role_state.max_load > 0 else 0.0

                if capacity_ratio > 1.2:  # Overload threshold
                    conflict = ConflictState(
                        conflict_id=f"ro_threshold_{role_id}_overload",
                        conflict_type=ConflictType.CAPACITY_OVERLOAD,
                        actor_id=0,
                        primary_entity_id=role_id,
                        secondary_entity_id=list(assigned_obligations)[0],  # Primary obligation
                        intensity=min(1.0, (capacity_ratio - 1.0) * 0.5),
                        resolution_probability=0.6,
                        escalation_rate=0.1
                    )
                    conflicts.append(conflict)

        return conflicts

    def _detect_pattern_based_conflicts(self, role_states: Dict[int, RoleState],
                                      obligation_assignments: Dict[int, Set[int]],
                                      context_influences: Dict[int, Dict[int, float]]) -> List[ConflictState]:
        """Detect conflicts using learned pattern matching."""
        self.performance_metrics["pattern_matches"] += 1

        conflicts = []

        # Use stored conflict patterns
        for pattern_key, pattern_data in self.conflict_patterns.items():
            pattern_matches = self._match_conflict_pattern(
                pattern_key, pattern_data, role_states, obligation_assignments, context_influences
            )

            for match in pattern_matches:
                conflicts.append(match)

        # Also run threshold detection as fallback
        threshold_conflicts = self._detect_threshold_based_conflicts(
            role_states, obligation_assignments, context_influences
        )

        # Merge and deduplicate
        all_conflicts = conflicts + threshold_conflicts
        seen_ids = set()
        unique_conflicts = []

        for conflict in all_conflicts:
            if conflict.conflict_id not in seen_ids:
                seen_ids.add(conflict.conflict_id)
                unique_conflicts.append(conflict)

        return unique_conflicts

    def _detect_predictive_conflicts(self, role_states: Dict[int, RoleState],
                                   obligation_assignments: Dict[int, Set[int]],
                                   context_influences: Dict[int, Dict[int, float]]) -> List[ConflictState]:
        """Detect conflicts using predictive analysis."""
        self.performance_metrics["predictive_detections"] += 1

        conflicts = []

        # Analyze trends and predict future conflicts
        for role_id, role_state in role_states.items():
            # Predict future load
            predicted_load = self._predict_role_load(role_state, 5)  # 5 steps ahead

            if predicted_load > role_state.max_load * 1.1:
                conflict = ConflictState(
                    conflict_id=f"predictive_load_{role_id}",
                    conflict_type=ConflictType.CAPACITY_OVERLOAD,
                    actor_id=0,
                    primary_entity_id=role_id,
                    secondary_entity_id=0,  # No specific secondary entity
                    intensity=min(1.0, (predicted_load / role_state.max_load - 1.0) * 0.7),
                    resolution_probability=0.5,
                    escalation_rate=0.05
                )
                conflicts.append(conflict)

        # Predict role-role conflicts based on activation trends
        role_ids = list(role_states.keys())
        for i in range(len(role_ids)):
            for j in range(i + 1, len(role_ids)):
                role1_id, role2_id = role_ids[i], role_ids[j]
                role1, role2 = role_states[role1_id], role_states[role2_id]

                # Predict future activation levels
                pred_act1 = self._predict_role_activation(role1, 3)
                pred_act2 = self._predict_role_activation(role2, 3)

                if pred_act1 > 0.7 and pred_act2 > 0.7:
                    # High activation of both roles may cause conflict
                    predicted_conflict = self._calculate_role_role_conflict_intensity(
                        role1, role2, obligation_assignments, context_influences
                    ) * 0.8  # Discount for prediction uncertainty

                    if predicted_conflict > self.capacity_params.conflict_threshold * 0.8:
                        conflict = ConflictState(
                            conflict_id=f"predictive_rr_{role1_id}_{role2_id}",
                            conflict_type=ConflictType.RESOURCE_CONTENTION,
                            actor_id=0,
                            primary_entity_id=role1_id,
                            secondary_entity_id=role2_id,
                            intensity=predicted_conflict,
                            resolution_probability=0.4,
                            escalation_rate=0.03
                        )
                        conflicts.append(conflict)

        return conflicts

    def _detect_behavioral_conflicts(self, role_states: Dict[int, RoleState],
                                   obligation_assignments: Dict[int, Set[int]],
                                   context_influences: Dict[int, Dict[int, float]]) -> List[ConflictState]:
        """Detect conflicts based on behavioral patterns and history."""
        conflicts = []

        # Analyze activation patterns for behavioral conflicts
        for role_id, role_state in role_states.items():
            # Check for erratic activation patterns
            activation_history = getattr(role_state, 'activation_history', [])
            if len(activation_history) >= 5:
                activations = [act for _, act in activation_history[-10:]]
                activation_variance = np.var(activations)

                if activation_variance > 0.2:  # High variance indicates behavioral instability
                    conflict = ConflictState(
                        conflict_id=f"behavioral_instability_{role_id}",
                        conflict_type=ConflictType.IDENTITY_STRAIN,
                        actor_id=0,
                        primary_entity_id=role_id,
                        secondary_entity_id=0,
                        intensity=min(1.0, activation_variance * 2.0),
                        resolution_probability=0.3,
                        escalation_rate=0.02
                    )
                    conflicts.append(conflict)

        # Check for obligation assignment conflicts
        obligation_conflicts = self._detect_obligation_assignment_conflicts(
            obligation_assignments, role_states
        )
        conflicts.extend(obligation_conflicts)

        return conflicts

    def _calculate_role_role_conflict_intensity(self, role1: RoleState, role2: RoleState,
                                              obligation_assignments: Dict[int, Set[int]],
                                              context_influences: Dict[int, Dict[int, float]]) -> float:
        """Calculate conflict intensity between two roles."""
        # Priority conflict
        priority_diff = abs(role1.calculate_effective_priority() - role2.calculate_effective_priority())
        priority_conflict = priority_diff * role1.activation_level * role2.activation_level

        # Resource conflict (shared obligations)
        role1_obligations = obligation_assignments.get(role1.role_id, set())
        role2_obligations = obligation_assignments.get(role2.role_id, set())
        shared_obligations = len(role1_obligations & role2_obligations)
        resource_conflict = (shared_obligations / max(1, len(role1_obligations | role2_obligations))) * 0.5

        # Load conflict
        combined_load = role1.current_load + role2.current_load
        load_conflict = max(0, (combined_load - (role1.max_load + role2.max_load) * 0.8) / (role1.max_load + role2.max_load))

        # Context conflict
        context_conflict = 0.0
        role1_contexts = context_influences.get(role1.role_id, {})
        role2_contexts = context_influences.get(role2.role_id, {})

        for ctx_id in set(role1_contexts.keys()) | set(role2_contexts.keys()):
            ctx_mod1 = role1_contexts.get(ctx_id, 0.0)
            ctx_mod2 = role2_contexts.get(ctx_id, 0.0)
            if ctx_mod1 * ctx_mod2 < 0:  # Opposing context influences
                context_conflict += abs(ctx_mod1 - ctx_mod2) * 0.2

        # Stability conflict
        stability_conflict = (1.0 - role1.stability_index) * (1.0 - role2.stability_index) * 0.3

        total_conflict = (priority_conflict * 0.25 + resource_conflict * 0.25 +
                         load_conflict * 0.2 + context_conflict * 0.15 + stability_conflict * 0.15)

        return min(1.0, total_conflict)

    def _determine_conflict_type(self, role1: RoleState, role2: RoleState,
                               obligation_assignments: Dict[int, Set[int]]) -> ConflictType:
        """Determine the type of conflict between two roles."""
        # Check for shared obligations
        role1_obligations = obligation_assignments.get(role1.role_id, set())
        role2_obligations = obligation_assignments.get(role2.role_id, set())

        if role1_obligations & role2_obligations:
            return ConflictType.RESOURCE_CONTENTION

        # Check priority difference
        priority_diff = abs(role1.calculate_effective_priority() - role2.calculate_effective_priority())
        if priority_diff > 0.3:
            return ConflictType.PRIORITY_CLASH

        # Check load levels
        combined_load_ratio = (role1.current_load + role2.current_load) / (role1.max_load + role2.max_load)
        if combined_load_ratio > 0.9:
            return ConflictType.CAPACITY_OVERLOAD

        # Default to identity strain
        return ConflictType.IDENTITY_STRAIN

    def _calculate_resolution_probability(self, conflict_intensity: float) -> float:
        """Calculate probability of conflict resolution."""
        # Lower intensity conflicts are easier to resolve
        base_probability = 0.8
        intensity_penalty = conflict_intensity * 0.6
        return max(0.1, base_probability - intensity_penalty)

    def _calculate_escalation_rate(self, conflict_intensity: float) -> float:
        """Calculate conflict escalation rate."""
        # Higher intensity conflicts escalate faster
        return 0.01 + conflict_intensity * 0.09

    def _assess_conflict_priority(self, conflict: ConflictState, role_states: Dict[int, RoleState]) -> ConflictPriority:
        """Assess the priority level of a conflict."""
        self.performance_metrics["priority_assessments"] += 1

        intensity = conflict.intensity
        conflict_type = conflict.conflict_type

        # Base priority from intensity
        if intensity > 0.8:
            base_priority = ConflictPriority.CRITICAL
        elif intensity > 0.6:
            base_priority = ConflictPriority.HIGH
        elif intensity > 0.4:
            base_priority = ConflictPriority.MEDIUM
        else:
            base_priority = ConflictPriority.LOW

        # Adjust for conflict type
        type_multiplier = {
            ConflictType.CAPACITY_OVERLOAD: 1.2,
            ConflictType.PRIORITY_CLASH: 1.1,
            ConflictType.RESOURCE_CONTENTION: 1.0,
            ConflictType.IDENTITY_STRAIN: 0.9,
            ConflictType.DEADLINE_PRESSURE: 1.3
        }.get(conflict_type, 1.0)

        # Adjust for role stability
        stability_factor = 1.0
        if conflict.primary_entity_id in role_states:
            primary_stability = role_states[conflict.primary_entity_id].stability_index
            stability_factor *= (2.0 - primary_stability)  # Less stable roles increase priority

        if conflict.secondary_entity_id in role_states:
            secondary_stability = role_states[conflict.secondary_entity_id].stability_index
            stability_factor *= (2.0 - secondary_stability)

        # Calculate final priority score
        priority_score = intensity * type_multiplier * stability_factor

        if priority_score > 0.9:
            return ConflictPriority.CRITICAL
        elif priority_score > 0.7:
            return ConflictPriority.HIGH
        elif priority_score > 0.5:
            return ConflictPriority.MEDIUM
        else:
            return ConflictPriority.LOW

    def _calculate_conflict_network_density(self, conflicts: List[ConflictState],
                                          role_states: Dict[int, RoleState]) -> float:
        """Calculate the density of the conflict network."""
        if not conflicts or len(role_states) < 2:
            return 0.0

        # Count unique roles involved in conflicts
        involved_roles = set()
        for conflict in conflicts:
            involved_roles.add(conflict.primary_entity_id)
            if hasattr(conflict, 'secondary_entity_id') and conflict.secondary_entity_id:
                involved_roles.add(conflict.secondary_entity_id)

        # Calculate network density
        num_roles = len(role_states)
        num_involved = len(involved_roles)
        num_possible_conflicts = num_roles * (num_roles - 1) / 2
        num_actual_conflicts = len(conflicts)

        if num_possible_conflicts == 0:
            return 0.0

        density = num_actual_conflicts / num_possible_conflicts
        return min(1.0, density)

    def _match_conflict_pattern(self, pattern_key: str, pattern_data: Dict[str, Any],
                              role_states: Dict[int, RoleState], obligation_assignments: Dict[int, Set[int]],
                              context_influences: Dict[int, Dict[int, float]]) -> List[ConflictState]:
        """Match conflicts against learned patterns."""
        # Simplified pattern matching - in practice this would be more sophisticated
        pattern_conflicts = []

        # Example: High priority + high load pattern
        if pattern_key == "high_priority_high_load":
            for role_id, role_state in role_states.items():
                if (role_state.calculate_effective_priority() > 0.7 and
                    role_state.current_load / role_state.max_load > 0.8):
                    conflict = ConflictState(
                        conflict_id=f"pattern_hphl_{role_id}",
                        conflict_type=ConflictType.CAPACITY_OVERLOAD,
                        actor_id=0,
                        primary_entity_id=role_id,
                        secondary_entity_id=0,
                        intensity=0.7,
                        resolution_probability=0.5,
                        escalation_rate=0.05
                    )
                    pattern_conflicts.append(conflict)

        return pattern_conflicts

    def _predict_role_load(self, role_state: RoleState, steps_ahead: int) -> float:
        """Predict future load for a role."""
        # Simple linear extrapolation
        load_history = getattr(role_state, 'load_history', [role_state.current_load])
        if len(load_history) >= 2:
            trend = load_history[-1] - load_history[-2]
            predicted_load = role_state.current_load + trend * steps_ahead
        else:
            predicted_load = role_state.current_load

        return max(0.0, predicted_load)

    def _predict_role_activation(self, role_state: RoleState, steps_ahead: int) -> float:
        """Predict future activation level for a role."""
        # Simple momentum-based prediction
        activation_history = getattr(role_state, 'activation_history', [])
        if len(activation_history) >= 2:
            recent_activations = [act for _, act in activation_history[-3:]]
            momentum = np.mean(np.diff(recent_activations)) if len(recent_activations) > 1 else 0.0
            predicted_activation = role_state.activation_level + momentum * steps_ahead
        else:
            predicted_activation = role_state.activation_level

        return max(0.0, min(1.0, predicted_activation))

    def _detect_obligation_assignment_conflicts(self, obligation_assignments: Dict[int, Set[int]],
                                              role_states: Dict[int, RoleState]) -> List[ConflictState]:
        """Detect conflicts in obligation assignments."""
        conflicts = []

        # Check for over-assignment
        obligation_role_counts = defaultdict(int)
        for role_obligations in obligation_assignments.values():
            for obl_id in role_obligations:
                obligation_role_counts[obl_id] += 1

        for obl_id, role_count in obligation_role_counts.items():
            if role_count > 3:  # Arbitrary threshold for over-assignment
                conflict = ConflictState(
                    conflict_id=f"assignment_overload_{obl_id}",
                    conflict_type=ConflictType.RESOURCE_CONTENTION,
                    actor_id=0,
                    primary_entity_id=obl_id,
                    secondary_entity_id=0,
                    intensity=min(1.0, (role_count - 3) * 0.2),
                    resolution_probability=0.7,
                    escalation_rate=0.02
                )
                conflicts.append(conflict)

        return conflicts

    def update_conflict_patterns(self, detected_conflicts: List[ConflictState],
                               role_states: Dict[int, RoleState], actor_id: int):
        """Update learned conflict patterns based on detection results."""
        # Store conflict patterns for future pattern-based detection
        for conflict in detected_conflicts:
            pattern_key = f"{conflict.conflict_type.value}_{conflict.primary_entity_id}"

            if pattern_key not in self.conflict_patterns:
                self.conflict_patterns[pattern_key] = {
                    'occurrences': 0,
                    'avg_intensity': 0.0,
                    'resolution_rate': 0.0,
                    'last_seen': None
                }

            pattern = self.conflict_patterns[pattern_key]
            pattern['occurrences'] += 1
            pattern['avg_intensity'] = (pattern['avg_intensity'] * (pattern['occurrences'] - 1) +
                                       conflict.intensity) / pattern['occurrences']
            pattern['last_seen'] = datetime.utcnow()

        # Maintain pattern history
        if len(self.conflict_patterns) > 100:  # Limit pattern storage
            # Remove oldest patterns
            sorted_patterns = sorted(self.conflict_patterns.items(),
                                   key=lambda x: x[1]['last_seen'] or datetime.min)
            patterns_to_remove = sorted_patterns[:-50]  # Keep 50 most recent
            for pattern_key, _ in patterns_to_remove:
                del self.conflict_patterns[pattern_key]

    def analyze_conflict_network(self, conflicts: List[ConflictState],
                               role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Analyze the network structure of conflicts."""
        self.performance_metrics["network_analyses"] += 1

        network_analysis = {
            'network_density': 0.0,
            'centrality_scores': {},
            'conflict_clusters': [],
            'network_resilience': 0.0,
            'cascade_potential': 0.0
        }

        if not conflicts:
            return network_analysis

        # Build conflict graph
        conflict_graph = defaultdict(set)
        for conflict in conflicts:
            primary = conflict.primary_entity_id
            secondary = conflict.secondary_entity_id or 0
            conflict_graph[primary].add(secondary)
            conflict_graph[secondary].add(primary)

        # Calculate centrality
        for role_id in role_states.keys():
            connections = len(conflict_graph[role_id])
            total_possible = len(role_states) - 1
            network_analysis['centrality_scores'][role_id] = connections / total_possible if total_possible > 0 else 0.0

        # Calculate network density
        total_connections = sum(len(connections) for connections in conflict_graph.values()) / 2  # Divide by 2 for undirected
        total_possible_connections = len(role_states) * (len(role_states) - 1) / 2
        network_analysis['network_density'] = total_connections / total_possible_connections if total_possible_connections > 0 else 0.0

        # Identify conflict clusters (simplified)
        visited = set()
        for role_id in role_states.keys():
            if role_id not in visited:
                cluster = self._find_conflict_cluster(role_id, conflict_graph, visited)
                if len(cluster) > 1:
                    network_analysis['conflict_clusters'].append(cluster)

        # Calculate network resilience (ability to withstand conflict removal)
        if conflict_graph:
            avg_connections = np.mean([len(connections) for connections in conflict_graph.values()])
            network_analysis['network_resilience'] = min(1.0, avg_connections / 5.0)  # Arbitrary scaling

        # Calculate cascade potential
        high_intensity_conflicts = sum(1 for c in conflicts if c.intensity > 0.7)
        network_analysis['cascade_potential'] = high_intensity_conflicts / len(conflicts) if conflicts else 0.0

        return network_analysis

    def _find_conflict_cluster(self, start_role: int, conflict_graph: Dict[int, Set[int]],
                             visited: Set[int]) -> Set[int]:
        """Find a connected cluster of conflicting roles."""
        cluster = set()
        queue = [start_role]

        while queue:
            current_role = queue.pop(0)
            if current_role not in visited:
                visited.add(current_role)
                cluster.add(current_role)

                # Add connected roles to queue
                for connected_role in conflict_graph[current_role]:
                    if connected_role not in visited:
                        queue.append(connected_role)

        return cluster

    def predict_conflict_evolution(self, current_conflicts: List[ConflictState],
                                 role_states: Dict[int, RoleState], steps_ahead: int = 10) -> Dict[str, Any]:
        """Predict how conflicts will evolve over time."""
        predictions = {
            'conflict_trajectory': [],
            'resolution_timeline': [],
            'escalation_risks': [],
            'new_conflict_probability': 0.0,
            'system_stability_forecast': 0.0
        }

        if not current_conflicts:
            predictions['system_stability_forecast'] = 1.0
            return predictions

        # Simulate conflict evolution
        simulated_conflicts = [conflict for conflict in current_conflicts]  # Copy

        for step in range(steps_ahead):
            step_data = {
                'step': step + 1,
                'active_conflicts': len(simulated_conflicts),
                'avg_intensity': np.mean([c.intensity for c in simulated_conflicts]) if simulated_conflicts else 0.0,
                'resolutions': 0,
                'escalations': 0
            }

            # Update conflicts for this step
            remaining_conflicts = []
            for conflict in simulated_conflicts:
                # Update conflict state
                conflict.update_intensity(1.0)  # dt = 1.0

                # Check for resolution
                if conflict.resolution_probability > np.random.random():
                    step_data['resolutions'] += 1
                else:
                    remaining_conflicts.append(conflict)

                # Check for escalation
                if conflict.intensity > 0.8:
                    step_data['escalations'] += 1

            simulated_conflicts = remaining_conflicts
            predictions['conflict_trajectory'].append(step_data)

        # Analyze trajectory
        total_resolutions = sum(step['resolutions'] for step in predictions['conflict_trajectory'])
        total_escalations = sum(step['escalations'] for step in predictions['conflict_trajectory'])

        predictions['resolution_timeline'] = [step['resolutions'] for step in predictions['conflict_trajectory']]
        predictions['escalation_risks'] = [step['escalations'] for step in predictions['conflict_trajectory']]

        # Estimate new conflict probability based on current system state
        avg_role_stability = np.mean([role.stability_index for role in role_states.values()])
        predictions['new_conflict_probability'] = max(0.0, 1.0 - avg_role_stability)

        # Forecast system stability
        final_active_conflicts = predictions['conflict_trajectory'][-1]['active_conflicts'] if predictions['conflict_trajectory'] else 0
        predictions['system_stability_forecast'] = max(0.0, 1.0 - (final_active_conflicts / 10.0))  # Arbitrary scaling

        return predictions

    def optimize_detection_parameters(self, detection_performance: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize conflict detection parameters based on performance."""
        optimizations = {
            'threshold_adjustments': {},
            'method_recommendations': [],
            'pattern_updates': [],
            'sensitivity_changes': {}
        }

        # Analyze detection performance
        false_positives = detection_performance.get('false_positives', 0)
        false_negatives = detection_performance.get('false_negatives', 0)
        true_positives = detection_performance.get('true_positives', 0)

        if false_positives > false_negatives:
            # Too sensitive - increase thresholds
            optimizations['threshold_adjustments']['conflict_threshold'] = 1.1  # Increase threshold
            optimizations['method_recommendations'].append('reduce_sensitivity')
        elif false_negatives > false_positives:
            # Not sensitive enough - decrease thresholds
            optimizations['threshold_adjustments']['conflict_threshold'] = 0.9  # Decrease threshold
            optimizations['method_recommendations'].append('increase_sensitivity')

        # Method performance analysis
        method_performance = detection_performance.get('method_performance', {})
        best_method = max(method_performance.items(), key=lambda x: x[1].get('accuracy', 0))[0] if method_performance else None

        if best_method:
            optimizations['method_recommendations'].append(f'prefer_{best_method}')

        return optimizations

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
