"""
TensionField Role Stability Analytics Engine

Advanced analytics for role stability assessment, degradation modeling,
and stabilization strategy optimization within the tension field simulation.

Target: Comprehensive role stability analysis and prediction.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures

from ..models import RoleState, ActorState, SimulationState
from ..config import config

logger = logging.getLogger(__name__)


class RoleStabilityEngine:
    """
    Comprehensive role stability analytics engine handling:

    - Stability assessment and scoring
    - Degradation trajectory modeling
    - Stabilization intervention optimization
    - Predictive stability forecasting
    - Comparative stability analysis
    - Stability pattern recognition
    """

    def __init__(self):
        self.stability_params = config.get_engine_params("role_engine")
        self.stability_cache = {}
        self.degradation_models = {}
        self.performance_metrics = {
            "stability_assessments": 0,
            "degradation_modeling": 0,
            "prediction_calculations": 0,
            "intervention_optimization": 0,
            "pattern_recognition": 0,
            "comparative_analysis": 0
        }

    def assess_role_stability(self, role_states: Dict[int, RoleState],
                            historical_data: Optional[Dict[int, List[Tuple[datetime, float]]]] = None) -> Dict[str, Any]:
        """
        Perform comprehensive stability assessment for all roles.

        Args:
            role_states: Current role states
            historical_data: Optional historical stability data

        Returns:
            Complete stability assessment
        """
        self.performance_metrics["stability_assessments"] += 1

        stability_assessment = {
            'individual_stability_scores': {},
            'system_stability_metrics': {},
            'stability_trends': {},
            'vulnerability_analysis': {},
            'stabilization_priorities': [],
            'predictive_stability': {}
        }

        # Individual role stability assessment
        for role_id, role_state in role_states.items():
            stability_assessment['individual_stability_scores'][role_id] = self._assess_individual_role_stability(
                role_state, historical_data.get(role_id) if historical_data else None
            )

        # System-wide stability metrics
        stability_assessment['system_stability_metrics'] = self._calculate_system_stability_metrics(
            stability_assessment['individual_stability_scores']
        )

        # Stability trends analysis
        if historical_data:
            stability_assessment['stability_trends'] = self._analyze_stability_trends(historical_data)

        # Vulnerability analysis
        stability_assessment['vulnerability_analysis'] = self._analyze_stability_vulnerabilities(
            role_states, stability_assessment['individual_stability_scores']
        )

        # Stabilization priorities
        stability_assessment['stabilization_priorities'] = self._determine_stabilization_priorities(
            stability_assessment['individual_stability_scores']
        )

        # Predictive stability analysis
        stability_assessment['predictive_stability'] = self._predict_stability_evolution(
            role_states, historical_data
        )

        return stability_assessment

    def _assess_individual_role_stability(self, role_state: RoleState,
                                        historical_stability: Optional[List[Tuple[datetime, float]]]) -> Dict[str, Any]:
        """Assess stability of an individual role."""
        stability_score = role_state.stability_index

        assessment = {
            'current_stability': stability_score,
            'stability_components': {},
            'volatility_measure': 0.0,
            'trend_analysis': {},
            'risk_factors': [],
            'stabilization_potential': 0.0
        }

        # Calculate stability components
        load_stability = 1.0 - min(1.0, role_state.current_load / role_state.max_load) if role_state.max_load > 0 else 1.0
        activation_stability = role_state.activation_level  # Higher activation generally more stable
        conflict_stability = 1.0 - min(1.0, role_state.conflict_count * 0.1)  # Fewer conflicts = more stable

        assessment['stability_components'] = {
            'load_stability': load_stability,
            'activation_stability': activation_stability,
            'conflict_stability': conflict_stability,
            'base_stability': stability_score
        }

        # Recalculate overall stability as weighted average
        weights = {'load_stability': 0.3, 'activation_stability': 0.2, 'conflict_stability': 0.3, 'base_stability': 0.2}
        assessment['current_stability'] = sum(
            component * weights[comp_name] for comp_name, component in assessment['stability_components'].items()
        )

        # Historical volatility analysis
        if historical_stability and len(historical_stability) > 1:
            stability_values = [stability for _, stability in historical_stability]
            assessment['volatility_measure'] = np.std(stability_values)

            # Trend analysis
            if len(stability_values) >= 3:
                try:
                    x = np.arange(len(stability_values)).reshape(-1, 1)
                    y = np.array(stability_values)
                    model = LinearRegression()
                    model.fit(x, y)

                    assessment['trend_analysis'] = {
                        'slope': float(model.coef_[0]),
                        'intercept': float(model.intercept_),
                        'trend_direction': 'improving' if model.coef_[0] > 0.001 else 'declining' if model.coef_[0] < -0.001 else 'stable',
                        'r_squared': float(model.score(x, y))
                    }
                except:
                    assessment['trend_analysis'] = {'slope': 0.0, 'trend_direction': 'unknown'}

        # Identify risk factors
        if role_state.current_load > role_state.max_load * 0.9:
            assessment['risk_factors'].append('overload_condition')
        if role_state.activation_level < 0.2:
            assessment['risk_factors'].append('low_activation')
        if role_state.conflict_count > 5:
            assessment['risk_factors'].append('high_conflict_frequency')
        if assessment.get('volatility_measure', 0.0) > 0.3:
            assessment['risk_factors'].append('high_volatility')

        # Calculate stabilization potential (ability to improve stability)
        base_potential = 1.0 - assessment['current_stability']
        risk_penalty = len(assessment['risk_factors']) * 0.1
        assessment['stabilization_potential'] = max(0.0, base_potential - risk_penalty)

        return assessment

    def _calculate_system_stability_metrics(self, individual_scores: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate system-wide stability metrics."""
        if not individual_scores:
            return {'overall_stability': 0.0, 'stability_distribution': {}, 'system_health': 'unknown'}

        stability_values = [score['current_stability'] for score in individual_scores.values()]

        system_metrics = {
            'overall_stability': float(np.mean(stability_values)),
            'stability_variance': float(np.var(stability_values)),
            'stability_range': float(np.max(stability_values) - np.min(stability_values)),
            'high_stability_count': sum(1 for s in stability_values if s > 0.8),
            'low_stability_count': sum(1 for s in stability_values if s < 0.4),
            'stability_distribution': {
                'excellent': sum(1 for s in stability_values if s > 0.9),
                'good': sum(1 for s in stability_values if 0.7 <= s <= 0.9),
                'fair': sum(1 for s in stability_values if 0.4 <= s <= 0.7),
                'poor': sum(1 for s in stability_values if s < 0.4)
            }
        }

        # System health assessment
        overall_stability = system_metrics['overall_stability']
        variance = system_metrics['stability_variance']

        if overall_stability > 0.8 and variance < 0.05:
            system_metrics['system_health'] = 'excellent'
        elif overall_stability > 0.6 and variance < 0.1:
            system_metrics['system_health'] = 'good'
        elif overall_stability > 0.4:
            system_metrics['system_health'] = 'fair'
        elif overall_stability > 0.2:
            system_metrics['system_health'] = 'poor'
        else:
            system_metrics['system_health'] = 'critical'

        return system_metrics

    def _analyze_stability_trends(self, historical_data: Dict[int, List[Tuple[datetime, float]]]) -> Dict[str, Any]:
        """Analyze stability trends across roles."""
        trends_analysis = {
            'role_trends': {},
            'system_trend': {},
            'convergence_analysis': {},
            'divergence_patterns': []
        }

        # Individual role trends
        for role_id, history in historical_data.items():
            if len(history) >= 5:
                stability_values = [stability for _, stability in history]
                trend = self._calculate_trend(stability_values)

                trends_analysis['role_trends'][role_id] = {
                    'trend_direction': trend['direction'],
                    'trend_strength': trend['strength'],
                    'volatility': np.std(stability_values),
                    'final_stability': stability_values[-1]
                }

        # System-wide trend
        if trends_analysis['role_trends']:
            system_stabilities = []
            role_ids = list(trends_analysis['role_trends'].keys())

            # Get stability values at each time point (simplified)
            max_history_length = max(len(historical_data[rid]) for rid in role_ids)
            for t in range(max_history_length):
                time_stabilities = []
                for role_id in role_ids:
                    if t < len(historical_data[role_id]):
                        time_stabilities.append(historical_data[role_id][t][1])

                if time_stabilities:
                    system_stabilities.append(np.mean(time_stabilities))

            if len(system_stabilities) >= 3:
                system_trend = self._calculate_trend(system_stabilities)
                trends_analysis['system_trend'] = system_trend

        # Convergence/divergence analysis
        if len(trends_analysis['role_trends']) >= 2:
            final_stabilities = [trend['final_stability'] for trend in trends_analysis['role_trends'].values()]
            initial_stabilities = []

            # Get initial stabilities
            for role_id in trends_analysis['role_trends'].keys():
                if historical_data[role_id]:
                    initial_stabilities.append(historical_data[role_id][0][1])

            if initial_stabilities and final_stabilities:
                initial_variance = np.var(initial_stabilities)
                final_variance = np.var(final_stabilities)

                trends_analysis['convergence_analysis'] = {
                    'initial_variance': float(initial_variance),
                    'final_variance': float(final_variance),
                    'convergence': 'yes' if final_variance < initial_variance * 0.8 else 'no',
                    'divergence': 'yes' if final_variance > initial_variance * 1.2 else 'no'
                }

        return trends_analysis

    def _calculate_trend(self, values: List[float]) -> Dict[str, Any]:
        """Calculate trend in a series of values."""
        if len(values) < 2:
            return {'direction': 'stable', 'strength': 0.0, 'slope': 0.0}

        try:
            x = np.arange(len(values))
            slope, intercept = np.polyfit(x, values, 1)
            r_squared = np.corrcoef(x, values)[0, 1] ** 2

            strength = abs(slope) * r_squared

            if slope > 0.001:
                direction = 'increasing'
            elif slope < -0.001:
                direction = 'decreasing'
            else:
                direction = 'stable'

            return {
                'direction': direction,
                'strength': float(strength),
                'slope': float(slope),
                'r_squared': float(r_squared)
            }
        except:
            return {'direction': 'unknown', 'strength': 0.0, 'slope': 0.0}

    def _analyze_stability_vulnerabilities(self, role_states: Dict[int, RoleState],
                                         stability_scores: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze vulnerabilities in role stability."""
        vulnerabilities = {
            'critical_vulnerabilities': [],
            'vulnerability_clusters': [],
            'systemic_weaknesses': [],
            'resilience_gaps': [],
            'intervention_targets': []
        }

        # Identify critical vulnerabilities
        for role_id, stability_score in stability_scores.items():
            stability = stability_score['current_stability']
            risk_factors = stability_score.get('risk_factors', [])

            if stability < 0.3 or len(risk_factors) >= 3:
                vulnerabilities['critical_vulnerabilities'].append({
                    'role_id': role_id,
                    'stability': stability,
                    'risk_factors': risk_factors,
                    'severity': 'critical' if stability < 0.2 else 'high'
                })

        # Find vulnerability clusters (roles that fail together)
        role_ids = list(stability_scores.keys())
        vulnerability_matrix = np.zeros((len(role_ids), len(role_ids)))

        for i, role1_id in enumerate(role_ids):
            for j, role2_id in enumerate(role_ids):
                if role1_id != role2_id:
                    # Simplified: roles are connected if they have similar risk factors
                    risk1 = set(stability_scores[role1_id].get('risk_factors', []))
                    risk2 = set(stability_scores[role2_id].get('risk_factors', []))
                    similarity = len(risk1 & risk2) / max(1, len(risk1 | risk2))
                    vulnerability_matrix[i, j] = similarity

        # Find clusters using simple threshold
        clusters = []
        visited = set()

        for i, role_id in enumerate(role_ids):
            if role_id not in visited:
                cluster = [role_id]
                visited.add(role_id)

                for j, other_role_id in enumerate(role_ids):
                    if other_role_id not in visited and vulnerability_matrix[i, j] > 0.5:
                        cluster.append(other_role_id)
                        visited.add(other_role_id)

                if len(cluster) > 1:
                    clusters.append(cluster)

        vulnerabilities['vulnerability_clusters'] = clusters

        # Identify systemic weaknesses
        all_risk_factors = []
        for stability_score in stability_scores.values():
            all_risk_factors.extend(stability_score.get('risk_factors', []))

        if all_risk_factors:
            risk_factor_counts = defaultdict(int)
            for factor in all_risk_factors:
                risk_factor_counts[factor] += 1

            # Systemic weaknesses are risk factors affecting >50% of roles
            total_roles = len(stability_scores)
            for factor, count in risk_factor_counts.items():
                if count > total_roles * 0.5:
                    vulnerabilities['systemic_weaknesses'].append({
                        'factor': factor,
                        'affected_roles': count,
                        'percentage': count / total_roles
                    })

        # Identify intervention targets (highest impact, lowest stability)
        intervention_candidates = []
        for role_id, stability_score in stability_scores.items():
            impact_score = (1.0 - stability_score['current_stability']) * stability_score.get('stabilization_potential', 0.0)
            intervention_candidates.append((role_id, impact_score))

        intervention_candidates.sort(key=lambda x: x[1], reverse=True)
        vulnerabilities['intervention_targets'] = [role_id for role_id, _ in intervention_candidates[:5]]

        return vulnerabilities

    def _determine_stabilization_priorities(self, stability_scores: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Determine priorities for stabilization interventions."""
        priorities = []

        for role_id, stability_score in stability_scores.items():
            priority_score = self._calculate_stabilization_priority(stability_score)

            priorities.append({
                'role_id': role_id,
                'priority_score': priority_score,
                'stability_level': stability_score['current_stability'],
                'risk_factors': stability_score.get('risk_factors', []),
                'stabilization_potential': stability_score.get('stabilization_potential', 0.0)
            })

        # Sort by priority score (descending)
        priorities.sort(key=lambda x: x['priority_score'], reverse=True)

        return priorities

    def _calculate_stabilization_priority(self, stability_score: Dict[str, Any]) -> float:
        """Calculate stabilization priority for a role."""
        stability = stability_score['current_stability']
        risk_factors = stability_score.get('risk_factors', [])
        stabilization_potential = stability_score.get('stabilization_potential', 0.0)

        # Base priority from low stability
        base_priority = 1.0 - stability

        # Risk factor multiplier
        risk_multiplier = 1.0 + len(risk_factors) * 0.2

        # Potential multiplier (higher potential = higher priority)
        potential_multiplier = 0.5 + stabilization_potential * 0.5

        priority = base_priority * risk_multiplier * potential_multiplier

        return min(1.0, priority)

    def _predict_stability_evolution(self, role_states: Dict[int, RoleState],
                                   historical_data: Optional[Dict[int, List[Tuple[datetime, float]]]]) -> Dict[str, Any]:
        """Predict future stability evolution."""
        self.performance_metrics["prediction_calculations"] += 1

        predictions = {
            'role_predictions': {},
            'system_prediction': {},
            'critical_events': [],
            'stabilization_timeline': []
        }

        # Predict individual role stability
        for role_id, role_state in role_states.items():
            history = historical_data.get(role_id) if historical_data else None

            if history and len(history) >= 3:
                stability_values = [stability for _, stability in history]
                prediction = self._predict_role_stability(stability_values, role_state)
                predictions['role_predictions'][role_id] = prediction

        # System-wide prediction
        if predictions['role_predictions']:
            system_stabilities = [pred.get('predicted_final_stability', 0.5)
                                for pred in predictions['role_predictions'].values()]

            predictions['system_prediction'] = {
                'predicted_avg_stability': float(np.mean(system_stabilities)),
                'predicted_stability_variance': float(np.var(system_stabilities)),
                'stability_trend': 'improving' if np.mean(system_stabilities) > 0.6 else 'declining'
            }

        # Identify critical events
        for role_id, prediction in predictions['role_predictions'].items():
            if prediction.get('collapse_probability', 0.0) > 0.7:
                predictions['critical_events'].append({
                    'role_id': role_id,
                    'event_type': 'stability_collapse',
                    'probability': prediction['collapse_probability'],
                    'time_to_event': prediction.get('steps_to_critical', 0)
                })

        return predictions

    def _predict_role_stability(self, historical_stability: List[float], role_state: RoleState) -> Dict[str, Any]:
        """Predict stability evolution for a single role."""
        prediction = {
            'predicted_trajectory': [],
            'predicted_final_stability': 0.0,
            'trend_confidence': 0.0,
            'collapse_probability': 0.0,
            'steps_to_critical': None,
            'stabilization_needed': False
        }

        if len(historical_stability) < 3:
            return prediction

        # Fit polynomial trend
        try:
            x = np.arange(len(historical_stability))
            y = np.array(historical_stability)

            # Try linear first
            poly_features = PolynomialFeatures(degree=2)
            x_poly = poly_features.fit_transform(x.reshape(-1, 1))

            model = LinearRegression()
            model.fit(x_poly, y)

            # Predict next 10 steps
            future_x = np.arange(len(historical_stability), len(historical_stability) + 10)
            future_x_poly = poly_features.transform(future_x.reshape(-1, 1))
            predictions = model.predict(future_x_poly)

            prediction['predicted_trajectory'] = [float(p) for p in predictions]
            prediction['predicted_final_stability'] = float(predictions[-1])
            prediction['trend_confidence'] = float(model.score(x_poly, y))

        except:
            # Fallback to simple linear prediction
            if len(historical_stability) >= 2:
                slope = historical_stability[-1] - historical_stability[-2]
                current = historical_stability[-1]
                prediction['predicted_trajectory'] = [current + slope * i for i in range(1, 11)]
                prediction['predicted_final_stability'] = prediction['predicted_trajectory'][-1]
                prediction['trend_confidence'] = 0.5

        # Calculate collapse probability
        if prediction['predicted_trajectory']:
            critical_threshold = 0.2
            steps_below_threshold = sum(1 for p in prediction['predicted_trajectory'] if p < critical_threshold)

            if steps_below_threshold > 0:
                prediction['collapse_probability'] = min(1.0, steps_below_threshold / len(prediction['predicted_trajectory']))
                prediction['steps_to_critical'] = next((i for i, p in enumerate(prediction['predicted_trajectory']) if p < critical_threshold), None)

        # Determine if stabilization is needed
        current_stability = role_state.stability_index
        predicted_final = prediction.get('predicted_final_stability', current_stability)

        prediction['stabilization_needed'] = predicted_final < 0.5 or (predicted_final - current_stability) < -0.1

        return prediction

    def optimize_stabilization_strategy(self, role_states: Dict[int, RoleState],
                                      stability_assessment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize stabilization strategies for maximum effectiveness.

        Args:
            role_states: Current role states
            stability_assessment: Current stability assessment

        Returns:
            Optimization recommendations
        """
        self.performance_metrics["intervention_optimization"] += 1

        optimization = {
            'optimal_interventions': [],
            'intervention_sequence': [],
            'resource_allocation': {},
            'expected_outcomes': {},
            'efficiency_score': 0.0
        }

        priorities = stability_assessment.get('stabilization_priorities', [])

        if not priorities:
            return optimization

        # Select optimal interventions based on priorities and constraints
        available_resources = 1.0  # Normalized resource availability
        selected_interventions = []

        for priority_item in priorities:
            role_id = priority_item['role_id']
            priority_score = priority_item['priority_score']

            # Calculate intervention cost and benefit
            intervention_cost = 0.1 + priority_score * 0.2  # Higher priority = higher cost
            intervention_benefit = priority_score * priority_item.get('stabilization_potential', 0.0)

            if intervention_cost <= available_resources and intervention_benefit > 0.1:
                selected_interventions.append({
                    'role_id': role_id,
                    'intervention_type': 'targeted_stabilization',
                    'cost': intervention_cost,
                    'expected_benefit': intervention_benefit,
                    'priority_score': priority_score
                })
                available_resources -= intervention_cost

        optimization['optimal_interventions'] = selected_interventions

        # Determine intervention sequence (most critical first)
        optimization['intervention_sequence'] = sorted(
            selected_interventions,
            key=lambda x: x['priority_score'],
            reverse=True
        )

        # Resource allocation
        total_allocated = sum(intervention['cost'] for intervention in selected_interventions)
        optimization['resource_allocation'] = {
            'total_allocated': total_allocated,
            'remaining_resources': available_resources,
            'allocation_efficiency': total_allocated / (total_allocated + available_resources) if (total_allocated + available_resources) > 0 else 0.0
        }

        # Expected outcomes
        total_benefit = sum(intervention['expected_benefit'] for intervention in selected_interventions)
        optimization['expected_outcomes'] = {
            'total_stability_improvement': total_benefit,
            'average_improvement_per_role': total_benefit / len(selected_interventions) if selected_interventions else 0.0,
            'system_stability_projection': stability_assessment['system_stability_metrics']['overall_stability'] + total_benefit * 0.5
        }

        # Overall efficiency score
        optimization['efficiency_score'] = total_benefit / (total_allocated + 0.001)

        return optimization

    def generate_stability_report(self, stability_assessment: Dict[str, Any],
                                simulation_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive stability report.

        Args:
            stability_assessment: Stability assessment results
            simulation_context: Simulation context information

        Returns:
            Formatted stability report
        """
        report = {
            'executive_summary': {},
            'detailed_findings': {},
            'recommendations': {},
            'risk_assessment': {},
            'future_projections': {},
            'generated_at': datetime.utcnow()
        }

        # Executive summary
        system_metrics = stability_assessment.get('system_stability_metrics', {})
        report['executive_summary'] = {
            'overall_system_stability': system_metrics.get('overall_stability', 0.0),
            'system_health': system_metrics.get('system_health', 'unknown'),
            'critical_roles_count': len(stability_assessment.get('vulnerability_analysis', {}).get('critical_vulnerabilities', [])),
            'stabilization_priority_count': len(stability_assessment.get('stabilization_priorities', [])),
            'key_risks': [v['factor'] for v in stability_assessment.get('vulnerability_analysis', {}).get('systemic_weaknesses', [])]
        }

        # Detailed findings
        report['detailed_findings'] = {
            'individual_role_stability': stability_assessment.get('individual_stability_scores', {}),
            'stability_distribution': system_metrics.get('stability_distribution', {}),
            'vulnerability_analysis': stability_assessment.get('vulnerability_analysis', {}),
            'trend_analysis': stability_assessment.get('stability_trends', {})
        }

        # Recommendations
        priorities = stability_assessment.get('stabilization_priorities', [])
        report['recommendations'] = {
            'immediate_actions': [p['role_id'] for p in priorities[:3]],  # Top 3 priorities
            'medium_term_goals': [p['role_id'] for p in priorities[3:6]],  # Next 3
            'monitoring_targets': [p['role_id'] for p in priorities if p['priority_score'] > 0.7],
            'preventive_measures': ['regular_stability_assessment', 'early_intervention_protocols']
        }

        # Risk assessment
        vulnerabilities = stability_assessment.get('vulnerability_analysis', {})
        report['risk_assessment'] = {
            'critical_risks': len(vulnerabilities.get('critical_vulnerabilities', [])),
            'systemic_weaknesses': vulnerabilities.get('systemic_weaknesses', []),
            'vulnerability_clusters': len(vulnerabilities.get('vulnerability_clusters', [])),
            'overall_risk_level': 'high' if len(vulnerabilities.get('critical_vulnerabilities', [])) > 2 else 'medium' if len(vulnerabilities.get('critical_vulnerabilities', [])) > 0 else 'low'
        }

        # Future projections
        predictions = stability_assessment.get('predictive_stability', {})
        report['future_projections'] = {
            'system_stability_trend': predictions.get('system_prediction', {}).get('stability_trend', 'unknown'),
            'critical_events_count': len(predictions.get('critical_events', [])),
            'predicted_stability_range': {
                'min': predictions.get('system_prediction', {}).get('predicted_avg_stability', 0.0) * 0.8,
                'max': predictions.get('system_prediction', {}).get('predicted_avg_stability', 0.0) * 1.2
            }
        }

        return report

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
