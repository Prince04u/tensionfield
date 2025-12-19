"""
TensionField Obligation Fulfillment Analytics Engine

Advanced analytics for obligation fulfillment patterns, success rates,
bottlenecks identification, and optimization strategies within the simulation.

Target: Comprehensive obligation fulfillment analysis and optimization.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from scipy import stats
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from ..models import ObligationState, RoleState, SimulationState
from ..config import config

logger = logging.getLogger(__name__)


class ObligationFulfillmentEngine:
    """
    Comprehensive obligation fulfillment analytics engine handling:

    - Fulfillment rate analysis and prediction
    - Bottleneck identification and resolution
    - Resource allocation optimization
    - Success pattern recognition
    - Comparative fulfillment analysis
    - Fulfillment strategy optimization
    """

    def __init__(self):
        self.fulfillment_params = config.get_engine_params("obligation_engine")
        self.fulfillment_cache = {}
        self.success_models = {}
        self.performance_metrics = {
            "fulfillment_analyses": 0,
            "bottleneck_identifications": 0,
            "prediction_calculations": 0,
            "optimization_runs": 0,
            "pattern_recognitions": 0,
            "comparative_analyses": 0
        }

    def analyze_fulfillment_patterns(self, obligation_states: Dict[int, ObligationState],
                                   role_states: Dict[int, RoleState],
                                   historical_data: Optional[Dict[int, List[Dict[str, Any]]]] = None) -> Dict[str, Any]:
        """
        Analyze comprehensive obligation fulfillment patterns.

        Args:
            obligation_states: Current obligation states
            role_states: Current role states
            historical_data: Optional historical fulfillment data

        Returns:
            Complete fulfillment analysis
        """
        self.performance_metrics["fulfillment_analyses"] += 1

        fulfillment_analysis = {
            'overall_fulfillment_metrics': {},
            'obligation_performance': {},
            'role_contribution_analysis': {},
            'bottleneck_analysis': {},
            'success_patterns': {},
            'failure_patterns': {},
            'predictive_fulfillment': {},
            'optimization_opportunities': {}
        }

        if not obligation_states:
            return fulfillment_analysis

        # Calculate overall fulfillment metrics
        fulfillment_analysis['overall_fulfillment_metrics'] = self._calculate_overall_fulfillment_metrics(
            obligation_states
        )

        # Analyze individual obligation performance
        for obl_id, obligation_state in obligation_states.items():
            fulfillment_analysis['obligation_performance'][obl_id] = self._analyze_obligation_performance(
                obligation_state, historical_data.get(obl_id) if historical_data else None
            )

        # Analyze role contributions to fulfillment
        fulfillment_analysis['role_contribution_analysis'] = self._analyze_role_contributions(
            obligation_states, role_states
        )

        # Identify bottlenecks
        fulfillment_analysis['bottleneck_analysis'] = self._identify_fulfillment_bottlenecks(
            obligation_states, role_states
        )

        # Recognize success and failure patterns
        fulfillment_analysis['success_patterns'] = self._recognize_success_patterns(
            obligation_states, role_states, historical_data
        )
        fulfillment_analysis['failure_patterns'] = self._recognize_failure_patterns(
            obligation_states, role_states, historical_data
        )

        # Predictive fulfillment analysis
        fulfillment_analysis['predictive_fulfillment'] = self._predict_fulfillment_outcomes(
            obligation_states, role_states
        )

        # Identify optimization opportunities
        fulfillment_analysis['optimization_opportunities'] = self._identify_optimization_opportunities(
            fulfillment_analysis
        )

        return fulfillment_analysis

    def _calculate_overall_fulfillment_metrics(self, obligation_states: Dict[int, ObligationState]) -> Dict[str, Any]:
        """Calculate overall obligation fulfillment metrics."""
        metrics = {
            'total_obligations': len(obligation_states),
            'completed_obligations': 0,
            'failed_obligations': 0,
            'in_progress_obligations': 0,
            'overall_completion_rate': 0.0,
            'average_completion_time': 0.0,
            'success_rate': 0.0,
            'failure_rate': 0.0,
            'completion_distribution': {}
        }

        completion_statuses = []
        completion_times = []
        successful_attempts = 0
        total_attempts = 0

        for obligation_state in obligation_states.values():
            completion_statuses.append(obligation_state.completion_status)

            if obligation_state.completion_status >= 1.0:
                metrics['completed_obligations'] += 1
            elif obligation_state.lifecycle_stage.value == 'failed':
                metrics['failed_obligations'] += 1
            else:
                metrics['in_progress_obligations'] += 1

            # Track attempts
            total_attempts += obligation_state.fulfillment_attempts
            successful_attempts += obligation_state.successful_fulfillments

            # Estimate completion time (simplified)
            if obligation_state.completion_status > 0.1:
                estimated_completion_time = obligation_state.time_remaining or 10  # Default estimate
                completion_times.append(estimated_completion_time)

        # Calculate rates
        total_obligations = len(obligation_states)
        if total_obligations > 0:
            metrics['overall_completion_rate'] = metrics['completed_obligations'] / total_obligations
            metrics['success_rate'] = successful_attempts / max(1, total_attempts)
            metrics['failure_rate'] = 1.0 - metrics['success_rate']

        if completion_times:
            metrics['average_completion_time'] = np.mean(completion_times)

        # Completion distribution
        if completion_statuses:
            hist, bin_edges = np.histogram(completion_statuses, bins=5, range=(0, 1))
            metrics['completion_distribution'] = {
                'bins': bin_edges.tolist(),
                'counts': hist.tolist(),
                'percentiles': {
                    '25th': float(np.percentile(completion_statuses, 25)),
                    '50th': float(np.percentile(completion_statuses, 50)),
                    '75th': float(np.percentile(completion_statuses, 75)),
                    '90th': float(np.percentile(completion_statuses, 90))
                }
            }

        return metrics

    def _analyze_obligation_performance(self, obligation_state: ObligationState,
                                      historical_data: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Analyze performance of individual obligation."""
        performance = {
            'current_status': obligation_state.lifecycle_stage.value,
            'completion_progress': obligation_state.completion_status,
            'time_pressure': 0.0,
            'success_probability': 0.0,
            'bottleneck_factors': [],
            'performance_trend': 'stable',
            'risk_assessment': 'low'
        }

        # Time pressure analysis
        if obligation_state.time_remaining is not None and obligation_state.deadline_steps is not None:
            time_ratio = obligation_state.time_remaining / obligation_state.deadline_steps
            performance['time_pressure'] = max(0.0, 1.0 - time_ratio)

        # Success probability estimation
        base_probability = obligation_state.completion_status
        time_factor = 1.0 - performance['time_pressure'] * 0.5
        attempt_factor = max(0.1, 1.0 - obligation_state.failure_count * 0.1)

        performance['success_probability'] = min(1.0, base_probability * time_factor * attempt_factor)

        # Identify bottleneck factors
        if obligation_state.current_load > obligation_state.base_load * 1.5:
            performance['bottleneck_factors'].append('overload')
        if performance['time_pressure'] > 0.8:
            performance['bottleneck_factors'].append('time_pressure')
        if not obligation_state.assigned_roles:
            performance['bottleneck_factors'].append('no_assignment')
        if obligation_state.spillover_risk > 0.7:
            performance['bottleneck_factors'].append('spillover_risk')

        # Performance trend analysis
        if historical_data and len(historical_data) >= 3:
            recent_progress = [record.get('completion_status', 0.0) for record in historical_data[-3:]]
            if len(recent_progress) >= 2:
                trend = recent_progress[-1] - recent_progress[0]
                if trend > 0.1:
                    performance['performance_trend'] = 'improving'
                elif trend < -0.1:
                    performance['performance_trend'] = 'declining'

        # Risk assessment
        risk_score = (len(performance['bottleneck_factors']) * 0.2 +
                     performance['time_pressure'] * 0.3 +
                     (1.0 - performance['success_probability']) * 0.3 +
                     obligation_state.spillover_risk * 0.2)

        if risk_score > 0.8:
            performance['risk_assessment'] = 'critical'
        elif risk_score > 0.6:
            performance['risk_assessment'] = 'high'
        elif risk_score > 0.4:
            performance['risk_assessment'] = 'medium'

        return performance

    def _analyze_role_contributions(self, obligation_states: Dict[int, ObligationState],
                                  role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Analyze role contributions to obligation fulfillment."""
        contribution_analysis = {
            'role_effectiveness': {},
            'load_distribution_efficiency': {},
            'specialization_benefits': {},
            'collaboration_patterns': {},
            'contribution_imbalance': {}
        }

        # Calculate role effectiveness
        role_contributions = defaultdict(list)
        role_loads = defaultdict(float)

        for obligation_state in obligation_states.values():
            for role_id, load_fraction in obligation_state.load_distribution.items():
                role_contributions[role_id].append(obligation_state.completion_status * load_fraction)
                role_loads[role_id] += load_fraction * obligation_state.base_load

        for role_id in role_states.keys():
            contributions = role_contributions[role_id]
            if contributions:
                avg_contribution = np.mean(contributions)
                total_load = role_loads[role_id]

                effectiveness = avg_contribution / max(0.1, total_load) if total_load > 0 else 0.0

                contribution_analysis['role_effectiveness'][role_id] = {
                    'average_contribution': float(avg_contribution),
                    'total_load': float(total_load),
                    'effectiveness_score': float(effectiveness),
                    'obligation_count': len(contributions)
                }

        # Analyze load distribution efficiency
        total_load = sum(role_loads.values())
        if total_load > 0:
            load_entropy = -sum((load / total_load) * np.log(load / total_load)
                              for load in role_loads.values() if load > 0)
            contribution_analysis['load_distribution_efficiency'] = {
                'entropy': float(load_entropy),
                'balance_score': 1.0 - float(np.std(list(role_loads.values())) / max(0.1, np.mean(list(role_loads.values())))),
                'utilization_rate': float(sum(1 for load in role_loads.values() if load > 0) / len(role_states))
            }

        return contribution_analysis

    def _identify_fulfillment_bottlenecks(self, obligation_states: Dict[int, ObligationState],
                                        role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Identify bottlenecks in obligation fulfillment."""
        self.performance_metrics["bottleneck_identifications"] += 1

        bottlenecks = {
            'capacity_bottlenecks': [],
            'assignment_bottlenecks': [],
            'resource_bottlenecks': [],
            'temporal_bottlenecks': [],
            'critical_path_obligations': [],
            'bottleneck_severity_score': 0.0
        }

        # Capacity bottlenecks
        for obl_id, obligation_state in obligation_states.items():
            if obligation_state.current_load > obligation_state.base_load * 1.8:
                bottlenecks['capacity_bottlenecks'].append({
                    'obligation_id': obl_id,
                    'overload_ratio': obligation_state.current_load / obligation_state.base_load,
                    'assigned_roles': list(obligation_state.assigned_roles)
                })

        # Assignment bottlenecks
        unassigned_obligations = [
            obl_id for obl_id, obl_state in obligation_states.items()
            if not obl_state.assigned_roles
        ]
        bottlenecks['assignment_bottlenecks'] = unassigned_obligations

        # Resource bottlenecks
        role_overloads = []
        for role_id, role_state in role_states.items():
            if role_state.current_load > role_state.max_load:
                overload_ratio = role_state.current_load / role_state.max_load
                role_overloads.append({
                    'role_id': role_id,
                    'overload_ratio': overload_ratio,
                    'affected_obligations': [
                        obl_id for obl_id, obl_state in obligation_states.items()
                        if role_id in obl_state.assigned_roles
                    ]
                })
        bottlenecks['resource_bottlenecks'] = role_overloads

        # Temporal bottlenecks
        urgent_obligations = []
        for obl_id, obligation_state in obligation_states.items():
            if (obligation_state.time_remaining is not None and
                obligation_state.deadline_steps is not None and
                obligation_state.time_remaining / obligation_state.deadline_steps < 0.2):
                urgent_obligations.append({
                    'obligation_id': obl_id,
                    'time_remaining': obligation_state.time_remaining,
                    'completion_status': obligation_state.completion_status
                })
        bottlenecks['temporal_bottlenecks'] = urgent_obligations

        # Critical path obligations (high dependency impact)
        for obl_id, obligation_state in obligation_states.items():
            dependency_impact = len(obligation_state.assigned_roles) * obligation_state.base_load
            if dependency_impact > 2.0:  # Arbitrary threshold
                bottlenecks['critical_path_obligations'].append({
                    'obligation_id': obl_id,
                    'dependency_impact': dependency_impact,
                    'risk_level': 'high' if dependency_impact > 3.0 else 'medium'
                })

        # Calculate overall bottleneck severity
        severity_components = [
            len(bottlenecks['capacity_bottlenecks']) * 0.3,
            len(bottlenecks['assignment_bottlenecks']) * 0.2,
            len(bottlenecks['resource_bottlenecks']) * 0.25,
            len(bottlenecks['temporal_bottlenecks']) * 0.15,
            len(bottlenecks['critical_path_obligations']) * 0.1
        ]
        bottlenecks['bottleneck_severity_score'] = min(1.0, sum(severity_components) / 5.0)

        return bottlenecks

    def _recognize_success_patterns(self, obligation_states: Dict[int, ObligationState],
                                  role_states: Dict[int, RoleState],
                                  historical_data: Optional[Dict[int, List[Dict[str, Any]]]]) -> Dict[str, Any]:
        """Recognize patterns in successful obligation fulfillment."""
        self.performance_metrics["pattern_recognitions"] += 1

        success_patterns = {
            'high_success_obligations': [],
            'success_factors': {},
            'role_success_contributions': {},
            'temporal_success_patterns': {},
            'load_success_correlations': {}
        }

        # Identify high success obligations
        for obl_id, obligation_state in obligation_states.items():
            success_rate = obligation_state.successful_fulfillments / max(1, obligation_state.fulfillment_attempts)
            if success_rate > 0.8 and obligation_state.fulfillment_attempts >= 3:
                success_patterns['high_success_obligations'].append({
                    'obligation_id': obl_id,
                    'success_rate': success_rate,
                    'attempts': obligation_state.fulfillment_attempts,
                    'characteristics': {
                        'load_level': obligation_state.base_load,
                        'has_deadline': obligation_state.deadline_steps is not None,
                        'assigned_roles_count': len(obligation_state.assigned_roles)
                    }
                })

        # Identify success factors
        success_factors = defaultdict(int)
        for obligation_state in obligation_states.values():
            if obligation_state.successful_fulfillments > 0:
                if obligation_state.deadline_steps and obligation_state.time_remaining and obligation_state.time_remaining > obligation_state.deadline_steps * 0.5:
                    success_factors['adequate_time_buffer'] += 1
                if len(obligation_state.assigned_roles) >= 2:
                    success_factors['multiple_role_assignment'] += 1
                if obligation_state.base_load < 2.0:
                    success_factors['manageable_load'] += 1
                if obligation_state.fulfillment_cost < 0.3:
                    success_factors['low_cost'] += 1

        success_patterns['success_factors'] = dict(success_factors)

        return success_patterns

    def _recognize_failure_patterns(self, obligation_states: Dict[int, ObligationState],
                                  role_states: Dict[int, RoleState],
                                  historical_data: Optional[Dict[int, List[Dict[str, Any]]]]) -> Dict[str, Any]:
        """Recognize patterns in obligation fulfillment failures."""
        failure_patterns = {
            'chronic_failure_obligations': [],
            'failure_factors': {},
            'role_failure_contributions': {},
            'cascade_failure_patterns': [],
            'failure_prevention_opportunities': {}
        }

        # Identify chronic failure obligations
        for obl_id, obligation_state in obligation_states.items():
            failure_rate = obligation_state.failure_count / max(1, obligation_state.fulfillment_attempts)
            if failure_rate > 0.6 and obligation_state.fulfillment_attempts >= 3:
                failure_patterns['chronic_failure_obligations'].append({
                    'obligation_id': obl_id,
                    'failure_rate': failure_rate,
                    'attempts': obligation_state.fulfillment_attempts,
                    'failure_reasons': []
                })

        # Identify failure factors
        failure_factors = defaultdict(int)
        for obligation_state in obligation_states.values():
            if obligation_state.failure_count > 0:
                if obligation_state.current_load > obligation_state.base_load * 1.5:
                    failure_factors['overload'] += 1
                if obligation_state.time_remaining is not None and obligation_state.time_remaining < 2:
                    failure_factors['time_pressure'] += 1
                if len(obligation_state.assigned_roles) == 0:
                    failure_factors['no_assignment'] += 1
                if obligation_state.spillover_risk > 0.8:
                    failure_factors['high_spillover_risk'] += 1

        failure_patterns['failure_factors'] = dict(failure_factors)

        return failure_patterns

    def _predict_fulfillment_outcomes(self, obligation_states: Dict[int, ObligationState],
                                    role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Predict future obligation fulfillment outcomes."""
        self.performance_metrics["prediction_calculations"] += 1

        predictions = {
            'obligation_predictions': {},
            'system_completion_forecast': {},
            'bottleneck_predictions': {},
            'intervention_predictions': {}
        }

        # Predict individual obligation outcomes
        for obl_id, obligation_state in obligation_states.items():
            prediction = self._predict_obligation_outcome(obligation_state, role_states)
            predictions['obligation_predictions'][obl_id] = prediction

        # System-level completion forecast
        all_completion_probs = [pred['completion_probability'] for pred in predictions['obligation_predictions'].values()]
        if all_completion_probs:
            predictions['system_completion_forecast'] = {
                'average_completion_probability': float(np.mean(all_completion_probs)),
                'completion_confidence_interval': {
                    'lower': float(np.percentile(all_completion_probs, 25)),
                    'upper': float(np.percentile(all_completion_probs, 75))
                },
                'expected_completion_time': self._estimate_system_completion_time(predictions['obligation_predictions'])
            }

        return predictions

    def _predict_obligation_outcome(self, obligation_state: ObligationState,
                                  role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Predict outcome for a single obligation."""
        prediction = {
            'completion_probability': 0.0,
            'expected_completion_time': None,
            'failure_probability': 0.0,
            'spillover_probability': obligation_state.spillover_risk,
            'confidence_level': 0.0
        }

        # Base completion probability
        base_probability = obligation_state.completion_status

        # Role effectiveness factor
        role_effectiveness = 0.0
        if obligation_state.assigned_roles:
            role_effectivenesses = []
            for role_id in obligation_state.assigned_roles:
                if role_id in role_states:
                    role = role_states[role_id]
                    effectiveness = role.stability_index * (1.0 - role.current_load / max(0.1, role.max_load))
                    role_effectivenesses.append(effectiveness)
            if role_effectivenesses:
                role_effectiveness = np.mean(role_effectivenesses)

        # Time pressure factor
        time_factor = 1.0
        if obligation_state.time_remaining is not None and obligation_state.deadline_steps is not None:
            time_ratio = obligation_state.time_remaining / obligation_state.deadline_steps
            time_factor = min(1.0, time_ratio + 0.5)  # Bonus for having time

        # Load factor
        load_factor = 1.0 - min(0.5, obligation_state.current_load / 5.0)  # Penalty for high load

        prediction['completion_probability'] = min(1.0, base_probability * role_effectiveness * time_factor * load_factor)
        prediction['failure_probability'] = 1.0 - prediction['completion_probability']

        # Estimate completion time
        if prediction['completion_probability'] > 0.1:
            remaining_work = 1.0 - obligation_state.completion_status
            daily_progress = 0.1 * role_effectiveness  # Simplified daily progress estimate
            prediction['expected_completion_time'] = remaining_work / max(0.01, daily_progress)

        prediction['confidence_level'] = 0.7  # Base confidence

        return prediction

    def _estimate_system_completion_time(self, obligation_predictions: Dict[int, Dict[str, Any]]) -> float:
        """Estimate completion time for the entire obligation system."""
        completion_times = [
            pred['expected_completion_time'] for pred in obligation_predictions.values()
            if pred['expected_completion_time'] is not None
        ]

        if completion_times:
            return float(np.percentile(completion_times, 80))  # 80th percentile for conservative estimate
        return None

    def _identify_optimization_opportunities(self, fulfillment_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Identify opportunities for fulfillment optimization."""
        opportunities = {
            'load_balancing_opportunities': [],
            'assignment_optimization': [],
            'resource_augmentation': [],
            'process_improvements': [],
            'priority_adjustments': []
        }

        # Load balancing opportunities
        bottlenecks = fulfillment_analysis.get('bottleneck_analysis', {})
        capacity_bottlenecks = bottlenecks.get('capacity_bottlenecks', [])
        if capacity_bottlenecks:
            opportunities['load_balancing_opportunities'] = [
                f"redistribute_load_obligation_{b['obligation_id']}" for b in capacity_bottlenecks
            ]

        # Assignment optimization
        assignment_bottlenecks = bottlenecks.get('assignment_bottlenecks', [])
        if assignment_bottlenecks:
            opportunities['assignment_optimization'] = [
                f"assign_roles_obligation_{obl_id}" for obl_id in assignment_bottlenecks
            ]

        # Resource augmentation
        resource_bottlenecks = bottlenecks.get('resource_bottlenecks', [])
        if resource_bottlenecks:
            opportunities['resource_augmentation'] = [
                f"augment_capacity_role_{b['role_id']}" for b in resource_bottlenecks
            ]

        # Process improvements
        overall_metrics = fulfillment_analysis.get('overall_fulfillment_metrics', {})
        success_rate = overall_metrics.get('success_rate', 0.0)
        if success_rate < 0.6:
            opportunities['process_improvements'].append('implement_success_patterns')
        if overall_metrics.get('failure_rate', 0.0) > 0.4:
            opportunities['process_improvements'].append('address_failure_patterns')

        return opportunities

    def optimize_fulfillment_strategy(self, obligation_states: Dict[int, ObligationState],
                                    role_states: Dict[int, RoleState],
                                    current_assignments: Dict[int, Set[int]]) -> Dict[str, Any]:
        """
        Optimize obligation fulfillment strategy.

        Args:
            obligation_states: Current obligation states
            role_states: Current role states
            current_assignments: Current role-obligation assignments

        Returns:
            Optimization recommendations
        """
        self.performance_metrics["optimization_runs"] += 1

        optimization = {
            'reassignment_recommendations': [],
            'load_redistribution': {},
            'priority_adjustments': {},
            'resource_allocations': {},
            'expected_improvements': {},
            'implementation_complexity': 'medium'
        }

        # Analyze current assignment effectiveness
        assignment_effectiveness = {}
        for obl_id, obligation_state in obligation_states.items():
            current_roles = current_assignments.get(obl_id, set())
            effectiveness = self._evaluate_assignment_effectiveness(obligation_state, current_roles, role_states)
            assignment_effectiveness[obl_id] = effectiveness

        # Identify poor assignments for reassignment
        poor_assignments = [
            obl_id for obl_id, effectiveness in assignment_effectiveness.items()
            if effectiveness['overall_score'] < 0.5
        ]

        # Generate reassignment recommendations
        for obl_id in poor_assignments:
            obligation_state = obligation_states[obl_id]
            current_roles = list(current_assignments.get(obl_id, set()))

            # Find better role assignments
            better_assignment = self._find_optimal_role_assignment(obligation_state, role_states, current_roles)

            if better_assignment != set(current_roles):
                optimization['reassignment_recommendations'].append({
                    'obligation_id': obl_id,
                    'current_assignment': current_roles,
                    'recommended_assignment': list(better_assignment),
                    'expected_improvement': 0.2  # Estimated improvement
                })

        # Calculate expected overall improvements
        reassignment_count = len(optimization['reassignment_recommendations'])
        optimization['expected_improvements'] = {
            'completion_rate_improvement': reassignment_count * 0.05,
            'efficiency_gain': reassignment_count * 0.03,
            'bottleneck_reduction': min(0.5, reassignment_count * 0.1)
        }

        return optimization

    def _evaluate_assignment_effectiveness(self, obligation_state: ObligationState,
                                         assigned_roles: Set[int], role_states: Dict[int, RoleState]) -> Dict[str, Any]:
        """Evaluate effectiveness of role assignment to obligation."""
        effectiveness = {
            'capacity_match': 0.0,
            'skill_alignment': 0.0,
            'load_balance': 0.0,
            'overall_score': 0.0
        }

        if not assigned_roles:
            return effectiveness

        # Capacity match
        total_assigned_capacity = sum(role_states[rid].max_load for rid in assigned_roles if rid in role_states)
        capacity_ratio = obligation_state.base_load / max(0.1, total_assigned_capacity)
        effectiveness['capacity_match'] = 1.0 - min(1.0, abs(1.0 - capacity_ratio))

        # Load balance (avoid overloading single roles)
        assigned_loads = [role_states[rid].current_load for rid in assigned_roles if rid in role_states]
        if assigned_loads:
            load_std = np.std(assigned_loads)
            avg_load = np.mean(assigned_loads)
            effectiveness['load_balance'] = 1.0 - min(1.0, load_std / max(0.1, avg_load))

        # Overall score (weighted average)
        effectiveness['overall_score'] = (
            effectiveness['capacity_match'] * 0.5 +
            effectiveness['load_balance'] * 0.3 +
            0.2  # Base score for having any assignment
        )

        return effectiveness

    def _find_optimal_role_assignment(self, obligation_state: ObligationState,
                                    role_states: Dict[int, RoleState], exclude_roles: List[int] = None) -> Set[int]:
        """Find optimal role assignment for an obligation."""
        if exclude_roles is None:
            exclude_roles = []

        # Score all available roles
        role_scores = {}
        for role_id, role_state in role_states.items():
            if role_id in exclude_roles:
                continue

            # Score based on capacity, current load, and stability
            capacity_score = min(1.0, role_state.max_load / max(0.1, obligation_state.base_load))
            load_score = 1.0 - min(1.0, role_state.current_load / max(0.1, role_state.max_load))
            stability_score = role_state.stability_index

            total_score = (capacity_score * 0.4 + load_score * 0.4 + stability_score * 0.2)
            role_scores[role_id] = total_score

        # Select top roles (up to 3 for redundancy)
        sorted_roles = sorted(role_scores.items(), key=lambda x: x[1], reverse=True)
        optimal_count = min(3, len(sorted_roles))

        return set(role_id for role_id, _ in sorted_roles[:optimal_count])

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
