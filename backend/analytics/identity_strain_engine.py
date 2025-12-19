"""
TensionField Identity Strain Analytics Engine

Advanced analytics for identity strain patterns, psychological tension analysis,
and coherence maintenance strategies within the actor's psychological landscape.

Target: Comprehensive identity strain analytics and intervention strategies.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from ..models import ActorState, RoleState, ConflictState
from ..config import config

logger = logging.getLogger(__name__)


class IdentityStrainEngine:
    """
    Comprehensive identity strain analytics engine handling:

    - Strain pattern analysis and clustering
    - Psychological tension modeling
    - Coherence degradation tracking
    - Intervention effectiveness analysis
    - Predictive strain modeling
    - Comparative strain analysis across scenarios
    """

    def __init__(self):
        self.strain_params = config.get_engine_params("tension_engine")
        self.strain_cache = {}
        self.pattern_library = {}
        self.intervention_history = defaultdict(list)
        self.performance_metrics = {
            "strain_analyses": 0,
            "pattern_recognitions": 0,
            "intervention_evaluations": 0,
            "predictive_modeling": 0,
            "clustering_operations": 0,
            "comparative_analyses": 0
        }

    def analyze_identity_strain_patterns(self, actor_state: ActorState,
                                       role_states: Dict[int, RoleState],
                                       conflicts: List[ConflictState],
                                       historical_strain: Optional[List[Tuple[datetime, float]]] = None) -> Dict[str, Any]:
        """
        Analyze comprehensive identity strain patterns and dynamics.

        Args:
            actor_state: Current actor state
            role_states: Active role states
            conflicts: Current conflicts
            historical_strain: Historical strain data

        Returns:
            Complete strain pattern analysis
        """
        self.performance_metrics["strain_analyses"] += 1

        strain_analysis = {
            'current_strain_profile': {},
            'strain_pattern_classification': {},
            'temporal_strain_dynamics': {},
            'strain_source_analysis': {},
            'psychological_impact_assessment': {},
            'intervention_opportunities': {},
            'predictive_strain_modeling': {},
            'strain_network_analysis': {}
        }

        # Current strain profile
        strain_analysis['current_strain_profile'] = {
            'total_strain': actor_state.identity_strain,
            'strain_components': {
                'coherence_strain': 1.0 - actor_state.identity_coherence,
                'conflict_strain': min(1.0, len(conflicts) * 0.1),
                'role_complexity_strain': min(1.0, len(role_states) / 10.0)
            },
            'strain_intensity': self._calculate_strain_intensity(actor_state, role_states, conflicts),
            'strain_stability': self._assess_strain_stability(historical_strain)
        }

        # Strain pattern classification
        strain_analysis['strain_pattern_classification'] = self._classify_strain_patterns(
            actor_state, role_states, conflicts, historical_strain
        )

        # Temporal dynamics
        if historical_strain:
            strain_analysis['temporal_strain_dynamics'] = self._analyze_temporal_strain_dynamics(historical_strain)

        # Strain source analysis
        strain_analysis['strain_source_analysis'] = self._analyze_strain_sources(actor_state, role_states, conflicts)

        # Psychological impact assessment
        strain_analysis['psychological_impact_assessment'] = self._assess_psychological_impact(
            strain_analysis['current_strain_profile']
        )

        # Intervention opportunities
        strain_analysis['intervention_opportunities'] = self._identify_intervention_opportunities(strain_analysis)

        # Predictive modeling
        strain_analysis['predictive_strain_modeling'] = self._predict_strain_evolution(
            actor_state, role_states, conflicts, historical_strain
        )

        # Strain network analysis
        strain_analysis['strain_network_analysis'] = self._analyze_strain_network(role_states, conflicts)

        return strain_analysis

    def _calculate_strain_intensity(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                  conflicts: List[ConflictState]) -> float:
        """Calculate the intensity of current identity strain."""
        # Base intensity from actor state
        base_intensity = actor_state.identity_strain

        # Conflict contribution
        conflict_intensity = min(1.0, len(conflicts) * 0.15)

        # Role complexity contribution
        role_count = len([r for r in role_states.values() if r.activation_level > 0.1])
        complexity_intensity = min(1.0, role_count / 8.0)  # Diminishing returns

        # Coherence deficit contribution
        coherence_intensity = (1.0 - actor_state.identity_coherence) * 0.8

        # Interaction effects (non-linear amplification)
        interaction_factor = 1.0 + (conflict_intensity * complexity_intensity * 0.5)

        total_intensity = (base_intensity * 0.4 + conflict_intensity * 0.25 +
                          complexity_intensity * 0.2 + coherence_intensity * 0.15) * interaction_factor

        return min(1.0, total_intensity)

    def _assess_strain_stability(self, historical_strain: Optional[List[Tuple[datetime, float]]]) -> float:
        """Assess the stability of strain over time."""
        if not historical_strain or len(historical_strain) < 3:
            return 0.5  # Default moderate stability

        strain_values = [strain for _, strain in historical_strain]

        # Calculate coefficient of variation
        cv = np.std(strain_values) / max(0.01, np.mean(strain_values))

        # Convert to stability score (lower CV = higher stability)
        stability = 1.0 - min(1.0, cv * 2.0)

        return stability

    def _classify_strain_patterns(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                conflicts: List[ConflictState],
                                historical_strain: Optional[List[Tuple[datetime, float]]]) -> Dict[str, Any]:
        """Classify strain patterns into recognizable categories."""
        classification = {
            'primary_pattern': 'unknown',
            'pattern_confidence': 0.0,
            'pattern_characteristics': {},
            'similar_patterns': [],
            'pattern_trend': 'stable'
        }

        current_strain = actor_state.identity_strain
        coherence = actor_state.identity_coherence

        # Pattern classification logic
        if current_strain > 0.8:
            if coherence < 0.3:
                classification['primary_pattern'] = 'acute_identity_crisis'
                classification['pattern_confidence'] = 0.9
            else:
                classification['primary_pattern'] = 'severe_adaptation_stress'
                classification['pattern_confidence'] = 0.8
        elif current_strain > 0.6:
            classification['primary_pattern'] = 'chronic_role_conflict'
            classification['pattern_confidence'] = 0.7
        elif current_strain > 0.4:
            classification['primary_pattern'] = 'moderate_identity_strain'
            classification['pattern_confidence'] = 0.6
        elif current_strain < 0.2:
            classification['primary_pattern'] = 'identity_harmony'
            classification['pattern_confidence'] = 0.8
        else:
            classification['primary_pattern'] = 'mild_adaptation'
            classification['pattern_confidence'] = 0.5

        # Analyze trend
        if historical_strain and len(historical_strain) >= 3:
            recent_strains = [s for _, s in historical_strain[-5:]]
            trend = np.polyfit(range(len(recent_strains)), recent_strains, 1)[0]

            if trend > 0.01:
                classification['pattern_trend'] = 'worsening'
            elif trend < -0.01:
                classification['pattern_trend'] = 'improving'
            else:
                classification['pattern_trend'] = 'stable'

        # Pattern characteristics
        classification['pattern_characteristics'] = {
            'conflict_driven': len(conflicts) > 2,
            'role_overload': len([r for r in role_states.values() if r.activation_level > 0.8]) > 0,
            'coherence_degraded': coherence < 0.6,
            'persistent': classification['pattern_trend'] in ['stable', 'worsening']
        }

        return classification

    def _analyze_temporal_strain_dynamics(self, historical_strain: List[Tuple[datetime, float]]) -> Dict[str, Any]:
        """Analyze how strain evolves over time."""
        dynamics = {
            'strain_trajectory': [],
            'volatility_analysis': {},
            'cyclical_patterns': {},
            'change_points': [],
            'long_term_trend': {}
        }

        if len(historical_strain) < 5:
            return dynamics

        strain_values = [strain for _, strain in historical_strain]

        # Strain trajectory
        dynamics['strain_trajectory'] = strain_values

        # Volatility analysis
        if len(strain_values) >= 10:
            window_size = min(10, len(strain_values) // 2)
            rolling_volatility = [
                np.std(strain_values[i:i + window_size])
                for i in range(len(strain_values) - window_size + 1)
            ]

            dynamics['volatility_analysis'] = {
                'rolling_volatility': rolling_volatility,
                'average_volatility': float(np.mean(rolling_volatility)),
                'volatility_trend': 'increasing' if rolling_volatility[-1] > rolling_volatility[0] else 'decreasing'
            }

        # Long-term trend
        if len(strain_values) >= 5:
            trend_slope, trend_intercept = np.polyfit(range(len(strain_values)), strain_values, 1)
            dynamics['long_term_trend'] = {
                'slope': float(trend_slope),
                'intercept': float(trend_intercept),
                'trend_direction': 'increasing' if trend_slope > 0.005 else 'decreasing' if trend_slope < -0.005 else 'stable',
                'r_squared': float(np.corrcoef(range(len(strain_values)), strain_values)[0, 1] ** 2)
            }

        return dynamics

    def _analyze_strain_sources(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                              conflicts: List[ConflictState]) -> Dict[str, Any]:
        """Analyze the sources contributing to identity strain."""
        source_analysis = {
            'primary_sources': [],
            'source_contributions': {},
            'interaction_effects': {},
            'source_hierarchy': []
        }

        # Calculate contributions from different sources
        conflict_contribution = min(1.0, len(conflicts) * 0.12)
        role_complexity_contribution = min(1.0, len(role_states) / 12.0)
        coherence_contribution = (1.0 - actor_state.identity_coherence) * 0.8

        # Role-specific contributions
        role_contributions = {}
        for role_id, role_state in role_states.items():
            role_strain = (1.0 - role_state.stability_index) * role_state.activation_level
            role_contributions[role_id] = role_strain

        source_analysis['source_contributions'] = {
            'inter_role_conflicts': conflict_contribution,
            'role_complexity': role_complexity_contribution,
            'coherence_deficit': coherence_contribution,
            'role_specific_strain': role_contributions
        }

        # Identify primary sources (top 3 contributors)
        all_contributions = [
            ('inter_role_conflicts', conflict_contribution),
            ('role_complexity', role_complexity_contribution),
            ('coherence_deficit', coherence_contribution)
        ] + [(f'role_{rid}', contrib) for rid, contrib in role_contributions.items()]

        sorted_sources = sorted(all_contributions, key=lambda x: x[1], reverse=True)
        source_analysis['primary_sources'] = [source for source, _ in sorted_sources[:3]]
        source_analysis['source_hierarchy'] = sorted_sources

        # Interaction effects
        if conflict_contribution > 0.3 and role_complexity_contribution > 0.3:
            source_analysis['interaction_effects']['conflict_complexity_amplification'] = conflict_contribution * role_complexity_contribution

        return source_analysis

    def _assess_psychological_impact(self, strain_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the psychological impact of current strain levels."""
        impact_assessment = {
            'impact_severity': 'low',
            'affected_psychological_domains': [],
            'cognitive_impairment': 0.0,
            'emotional_distress': 0.0,
            'behavioral_disruption': 0.0,
            'long_term_risk': 0.0,
            'recovery_difficulty': 0.0
        }

        total_strain = strain_profile['total_strain']
        strain_intensity = strain_profile['strain_intensity']

        # Impact severity classification
        if strain_intensity > 0.8:
            impact_assessment['impact_severity'] = 'severe'
        elif strain_intensity > 0.6:
            impact_assessment['impact_severity'] = 'moderate'
        elif strain_intensity > 0.4:
            impact_assessment['impact_severity'] = 'mild'

        # Affected domains
        if total_strain > 0.7:
            impact_assessment['affected_psychological_domains'].extend(['self_concept', 'decision_making', 'emotional_regulation'])
        elif total_strain > 0.5:
            impact_assessment['affected_psychological_domains'].extend(['decision_making', 'emotional_regulation'])
        elif total_strain > 0.3:
            impact_assessment['affected_psychological_domains'].append('emotional_regulation')

        # Specific impact metrics
        impact_assessment['cognitive_impairment'] = min(1.0, strain_intensity * 0.8)
        impact_assessment['emotional_distress'] = min(1.0, strain_intensity * 0.9)
        impact_assessment['behavioral_disruption'] = min(1.0, strain_intensity * 0.6)
        impact_assessment['long_term_risk'] = min(1.0, strain_intensity * 0.7)
        impact_assessment['recovery_difficulty'] = min(1.0, strain_intensity * 0.8)

        return impact_assessment

    def _identify_intervention_opportunities(self, strain_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Identify opportunities for strain intervention."""
        opportunities = {
            'immediate_interventions': [],
            'preventive_measures': [],
            'long_term_strategies': [],
            'intervention_priorities': [],
            'expected_effectiveness': {}
        }

        strain_profile = strain_analysis['current_strain_profile']
        strain_intensity = strain_profile['strain_intensity']
        psychological_impact = strain_analysis['psychological_impact_assessment']

        # Immediate interventions for high strain
        if strain_intensity > 0.7:
            opportunities['immediate_interventions'].extend([
                'cognitive_reframing',
                'role_boundary_setting',
                'stress_reduction_techniques'
            ])

        # Preventive measures
        if strain_intensity > 0.4:
            opportunities['preventive_measures'].extend([
                'regular_coherence_assessment',
                'role_load_monitoring',
                'conflict_early_detection'
            ])

        # Long-term strategies
        opportunities['long_term_strategies'].extend([
            'identity_integration_work',
            'role_specialization_development',
            'resilience_building'
        ])

        # Intervention priorities based on psychological impact
        impact_severity = psychological_impact['impact_severity']
        if impact_severity == 'severe':
            opportunities['intervention_priorities'] = ['immediate_interventions', 'preventive_measures', 'long_term_strategies']
        elif impact_severity == 'moderate':
            opportunities['intervention_priorities'] = ['preventive_measures', 'immediate_interventions', 'long_term_strategies']
        else:
            opportunities['intervention_priorities'] = ['long_term_strategies', 'preventive_measures', 'immediate_interventions']

        # Expected effectiveness
        opportunities['expected_effectiveness'] = {
            'immediate_interventions': 0.7,
            'preventive_measures': 0.8,
            'long_term_strategies': 0.6
        }

        return opportunities

    def _predict_strain_evolution(self, actor_state: ActorState, role_states: Dict[int, RoleState],
                                conflicts: List[ConflictState],
                                historical_strain: Optional[List[Tuple[datetime, float]]]) -> Dict[str, Any]:
        """Predict how identity strain will evolve."""
        self.performance_metrics["predictive_modeling"] += 1

        prediction = {
            'strain_trajectory': [],
            'critical_thresholds': [],
            'intervention_points': [],
            'long_term_outcome': {},
            'confidence_level': 0.0
        }

        current_strain = actor_state.identity_strain

        # Generate prediction based on current conditions
        base_trend = 0.0  # Assume stable by default

        # Adjust trend based on current conditions
        if len(conflicts) > 3:
            base_trend += 0.02  # Conflicts increase strain
        if len(role_states) > 6:
            base_trend += 0.01  # Role complexity increases strain
        if actor_state.identity_coherence < 0.5:
            base_trend += 0.015  # Low coherence increases strain

        if actor_state.identity_coherence > 0.8:
            base_trend -= 0.01  # High coherence decreases strain

        # Generate trajectory
        for step in range(1, 11):  # 10-step prediction
            predicted_strain = current_strain + base_trend * step
            predicted_strain = max(0.0, min(1.0, predicted_strain))
            prediction['strain_trajectory'].append(predicted_strain)

        # Identify critical thresholds
        for i, strain in enumerate(prediction['strain_trajectory']):
            if strain > 0.8:
                prediction['critical_thresholds'].append({
                    'step': i + 1,
                    'strain_level': strain,
                    'severity': 'crisis'
                })
            elif strain > 0.6:
                prediction['critical_thresholds'].append({
                    'step': i + 1,
                    'strain_level': strain,
                    'severity': 'high'
                })

        # Intervention points
        for i, strain in enumerate(prediction['strain_trajectory']):
            if strain > 0.5 and i < 7:  # Early intervention possible
                prediction['intervention_points'].append({
                    'step': i + 1,
                    'recommended_action': 'preventive_intervention'
                })

        # Long-term outcome
        final_strain = prediction['strain_trajectory'][-1]
        if final_strain < 0.3:
            prediction['long_term_outcome'] = {'outlook': 'positive', 'stability': 'high'}
        elif final_strain < 0.6:
            prediction['long_term_outcome'] = {'outlook': 'stable', 'stability': 'moderate'}
        else:
            prediction['long_term_outcome'] = {'outlook': 'concerning', 'stability': 'low'}

        prediction['confidence_level'] = 0.65

        return prediction

    def _analyze_strain_network(self, role_states: Dict[int, RoleState], conflicts: List[ConflictState]) -> Dict[str, Any]:
        """Analyze the network of strain relationships."""
        network_analysis = {
            'strain_connections': [],
            'network_density': 0.0,
            'central_strain_nodes': [],
            'strain_propagation_paths': [],
            'network_resilience': 0.0
        }

        # Build strain connection network
        connections = []

        # Direct conflict connections
        for conflict in conflicts:
            connections.append({
                'source': f'role_{conflict.primary_entity_id}',
                'target': f'role_{conflict.secondary_entity_id}',
                'strength': conflict.intensity,
                'type': 'conflict'
            })

        # Role activation correlations (simplified)
        role_ids = list(role_states.keys())
        for i in range(len(role_ids)):
            for j in range(i + 1, len(role_ids)):
                role1, role2 = role_states[role_ids[i]], role_states[role_ids[j]]
                activation_correlation = abs(role1.activation_level - role2.activation_level)

                if activation_correlation < 0.3:  # Similar activations
                    connections.append({
                        'source': f'role_{role_ids[i]}',
                        'target': f'role_{role_ids[j]}',
                        'strength': 1.0 - activation_correlation,
                        'type': 'activation_similarity'
                    })

        network_analysis['strain_connections'] = connections

        # Calculate network density
        total_roles = len(role_states)
        if total_roles > 1:
            max_possible_connections = total_roles * (total_roles - 1) / 2
            network_analysis['network_density'] = len(connections) / max_possible_connections

        # Identify central nodes
        centrality_scores = defaultdict(float)
        for connection in connections:
            centrality_scores[connection['source']] += connection['strength']
            centrality_scores[connection['target']] += connection['strength']

        sorted_centrality = sorted(centrality_scores.items(), key=lambda x: x[1], reverse=True)
        network_analysis['central_strain_nodes'] = [
            {'node': node, 'centrality': score} for node, score in sorted_centrality[:3]
        ]

        return network_analysis

    def cluster_strain_patterns(self, strain_profiles: List[Dict[str, Any]],
                              n_clusters: int = 3) -> Dict[str, Any]:
        """
        Cluster strain patterns to identify common psychological profiles.

        Args:
            strain_profiles: List of strain profile data
            n_clusters: Number of clusters to create

        Returns:
            Clustering results
        """
        self.performance_metrics["clustering_operations"] += 1

        clustering_results = {
            'cluster_labels': [],
            'cluster_centers': [],
            'cluster_characteristics': {},
            'pattern_interpretation': {},
            'cluster_stability': 0.0
        }

        if len(strain_profiles) < n_clusters * 2:
            return clustering_results

        # Prepare features for clustering
        features = []
        for profile in strain_profiles:
            feature_vector = [
                profile.get('total_strain', 0.0),
                profile.get('coherence_strain', 0.0),
                profile.get('conflict_strain', 0.0),
                profile.get('role_complexity_strain', 0.0),
                profile.get('strain_intensity', 0.0)
            ]
            features.append(feature_vector)

        # Standardize features
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(features)

        # Perform clustering
        kmeans = KMeans(n_clusters=min(n_clusters, len(features)), random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(scaled_features)

        clustering_results['cluster_labels'] = cluster_labels.tolist()
        clustering_results['cluster_centers'] = kmeans.cluster_centers_.tolist()

        # Analyze cluster characteristics
        for cluster_id in range(kmeans.n_clusters):
            cluster_mask = cluster_labels == cluster_id
            cluster_profiles = [strain_profiles[i] for i in range(len(strain_profiles)) if cluster_mask[i]]

            if cluster_profiles:
                avg_total_strain = np.mean([p.get('total_strain', 0.0) for p in cluster_profiles])
                avg_intensity = np.mean([p.get('strain_intensity', 0.0) for p in cluster_profiles])

                clustering_results['cluster_characteristics'][cluster_id] = {
                    'size': len(cluster_profiles),
                    'avg_total_strain': float(avg_total_strain),
                    'avg_intensity': float(avg_intensity),
                    'strain_variability': float(np.std([p.get('total_strain', 0.0) for p in cluster_profiles])),
                    'dominant_pattern': self._interpret_cluster_pattern(avg_total_strain, avg_intensity)
                }

        return clustering_results

    def _interpret_cluster_pattern(self, avg_strain: float, avg_intensity: float) -> str:
        """Interpret the psychological pattern of a strain cluster."""
        if avg_strain > 0.7 and avg_intensity > 0.8:
            return 'acute_identity_crisis'
        elif avg_strain > 0.6 and avg_intensity > 0.6:
            return 'chronic_adaptation_stress'
        elif avg_strain > 0.4 and avg_intensity > 0.5:
            return 'moderate_role_conflict'
        elif avg_strain < 0.3 and avg_intensity < 0.4:
            return 'identity_harmony'
        else:
            return 'mild_adaptation_challenge'

    def evaluate_intervention_effectiveness(self, intervention_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Evaluate the effectiveness of strain interventions over time.

        Args:
            intervention_history: Historical intervention data

        Returns:
            Intervention effectiveness analysis
        """
        self.performance_metrics["intervention_evaluations"] += 1

        effectiveness_analysis = {
            'intervention_success_rates': {},
            'most_effective_interventions': [],
            'intervention_trends': {},
            'side_effect_analysis': {},
            'recommendations': []
        }

        if not intervention_history:
            return effectiveness_analysis

        # Analyze success rates by intervention type
        intervention_results = defaultdict(lambda: {'attempts': 0, 'successes': 0, 'avg_improvement': 0.0})

        for intervention in intervention_history:
            intervention_type = intervention.get('type', 'unknown')
            success = intervention.get('success', False)
            improvement = intervention.get('strain_improvement', 0.0)

            intervention_results[intervention_type]['attempts'] += 1
            if success:
                intervention_results[intervention_type]['successes'] += 1
            intervention_results[intervention_type]['avg_improvement'] += improvement

        # Calculate success rates
        for intervention_type, results in intervention_results.items():
            success_rate = results['successes'] / max(1, results['attempts'])
            avg_improvement = results['avg_improvement'] / max(1, results['attempts'])

            effectiveness_analysis['intervention_success_rates'][intervention_type] = {
                'success_rate': success_rate,
                'avg_improvement': avg_improvement,
                'attempts': results['attempts']
            }

        # Identify most effective interventions
        sorted_interventions = sorted(
            effectiveness_analysis['intervention_success_rates'].items(),
            key=lambda x: x[1]['success_rate'] * x[1]['avg_improvement'],
            reverse=True
        )
        effectiveness_analysis['most_effective_interventions'] = [
            intervention for intervention, _ in sorted_interventions[:3]
        ]

        return effectiveness_analysis

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
