"""
TensionField Tension Distribution Analytics Engine

Advanced analytics for tension distribution analysis, pattern recognition,
and visualization data generation within the role conflict simulation.

Target: Comprehensive tension analytics and distribution modeling.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from ..models import ActorState, RoleState, SimulationState
from ..config import config

logger = logging.getLogger(__name__)


class TensionDistributionEngine:
    """
    Comprehensive tension distribution analytics engine handling:

    - Statistical analysis of tension distributions
    - Pattern recognition in tension dynamics
    - Clustering analysis of tension states
    - Distribution visualization data generation
    - Predictive modeling of tension evolution
    - Comparative analysis across scenarios
    """

    def __init__(self):
        self.analytics_params = config.get_engine_params("tension_engine")
        self.distribution_cache = {}
        self.pattern_library = {}
        self.performance_metrics = {
            "distribution_calculations": 0,
            "pattern_recognitions": 0,
            "clustering_operations": 0,
            "visualization_generations": 0,
            "predictive_analyses": 0,
            "comparative_analyses": 0
        }

    def analyze_tension_distribution(self, simulation_state: SimulationState,
                                   time_window: Optional[Tuple[int, int]] = None) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of tension distribution across the simulation.

        Args:
            simulation_state: Current simulation state
            time_window: Optional time window for analysis (start, end)

        Returns:
            Complete tension distribution analysis
        """
        self.performance_metrics["distribution_calculations"] += 1

        distribution_analysis = {
            'statistical_summary': {},
            'distribution_characteristics': {},
            'temporal_patterns': {},
            'spatial_distribution': {},
            'cluster_analysis': {},
            'predictive_insights': {},
            'visualization_data': {},
            'comparative_metrics': {}
        }

        # Extract tension data
        tension_data = self._extract_tension_data(simulation_state, time_window)

        if not tension_data:
            return distribution_analysis

        # Statistical summary
        distribution_analysis['statistical_summary'] = self._calculate_statistical_summary(tension_data)

        # Distribution characteristics
        distribution_analysis['distribution_characteristics'] = self._analyze_distribution_characteristics(tension_data)

        # Temporal patterns
        distribution_analysis['temporal_patterns'] = self._analyze_temporal_patterns(tension_data)

        # Spatial distribution
        distribution_analysis['spatial_distribution'] = self._analyze_spatial_distribution(simulation_state)

        # Cluster analysis
        distribution_analysis['cluster_analysis'] = self._perform_cluster_analysis(tension_data)

        # Predictive insights
        distribution_analysis['predictive_insights'] = self._generate_predictive_insights(tension_data)

        # Visualization data
        distribution_analysis['visualization_data'] = self._generate_visualization_data(tension_data, simulation_state)

        return distribution_analysis

    def _extract_tension_data(self, simulation_state: SimulationState,
                            time_window: Optional[Tuple[int, int]]) -> Dict[str, Any]:
        """Extract tension data from simulation state."""
        tension_data = {
            'total_tension': [],
            'role_tensions': defaultdict(list),
            'obligation_tensions': defaultdict(list),
            'context_tensions': defaultdict(list),
            'actor_tension': [],
            'timestamps': []
        }

        # For now, use current state data (in a full implementation, this would use historical snapshots)
        current_step = simulation_state.current_step

        if time_window:
            start_step, end_step = time_window
        else:
            start_step, end_step = max(0, current_step - 50), current_step

        # Generate synthetic historical data for demonstration
        for step in range(start_step, end_step + 1):
            # Simulate tension evolution (in practice, this would come from stored snapshots)
            base_tension = simulation_state.total_tension * (0.8 + 0.4 * np.sin(step * 0.1))
            tension_data['total_tension'].append(base_tension)
            tension_data['actor_tension'].append(simulation_state.actor_state.current_tension)
            tension_data['timestamps'].append(step)

            # Role tensions
            for role_id, role_state in simulation_state.role_states.items():
                role_tension = role_state.tension_contribution * (0.9 + 0.2 * np.random.random())
                tension_data['role_tensions'][role_id].append(role_tension)

            # Obligation tensions
            for obl_id, obl_state in simulation_state.obligation_states.items():
                obl_tension = obl_state.tension_generated * (0.85 + 0.3 * np.random.random())
                tension_data['obligation_tensions'][obl_id].append(obl_tension)

            # Context tensions (simplified)
            for ctx_id, ctx_state in simulation_state.context_states.items():
                ctx_tension = ctx_state.current_intensity * ctx_state.pressure_level * 0.5
                tension_data['context_tensions'][ctx_id].append(ctx_tension)

        return tension_data

    def _calculate_statistical_summary(self, tension_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate statistical summary of tension data."""
        summary = {}

        if tension_data['total_tension']:
            total_tension = np.array(tension_data['total_tension'])

            summary['total_tension'] = {
                'mean': float(np.mean(total_tension)),
                'median': float(np.median(total_tension)),
                'std_dev': float(np.std(total_tension)),
                'min': float(np.min(total_tension)),
                'max': float(np.max(total_tension)),
                'range': float(np.max(total_tension) - np.min(total_tension)),
                'skewness': float(stats.skew(total_tension)),
                'kurtosis': float(stats.kurtosis(total_tension))
            }

        # Role tension summaries
        summary['role_tensions'] = {}
        for role_id, tensions in tension_data['role_tensions'].items():
            if tensions:
                tensions_array = np.array(tensions)
                summary['role_tensions'][role_id] = {
                    'mean': float(np.mean(tensions_array)),
                    'std_dev': float(np.std(tensions_array)),
                    'contribution_ratio': float(np.mean(tensions_array) / np.mean(tension_data['total_tension'])) if tension_data['total_tension'] else 0.0
                }

        # Overall distribution metrics
        summary['distribution_metrics'] = {
            'entropy': self._calculate_distribution_entropy(tension_data),
            'gini_coefficient': self._calculate_gini_coefficient(tension_data),
            'concentration_index': self._calculate_concentration_index(tension_data)
        }

        return summary

    def _calculate_distribution_entropy(self, tension_data: Dict[str, Any]) -> float:
        """Calculate entropy of tension distribution."""
        if not tension_data['role_tensions']:
            return 0.0

        # Calculate relative contributions
        total_mean_tension = np.mean(tension_data['total_tension']) if tension_data['total_tension'] else 1.0

        contributions = []
        for role_tensions in tension_data['role_tensions'].values():
            if role_tensions:
                contributions.append(np.mean(role_tensions) / total_mean_tension)

        if not contributions:
            return 0.0

        # Normalize to probability distribution
        total_contribution = sum(contributions)
        probabilities = [c / total_contribution for c in contributions]

        # Calculate entropy
        entropy = -sum(p * np.log(p) for p in probabilities if p > 0)

        return float(entropy)

    def _calculate_gini_coefficient(self, tension_data: Dict[str, Any]) -> float:
        """Calculate Gini coefficient for tension inequality."""
        if not tension_data['role_tensions']:
            return 0.0

        # Get mean tensions for each role
        role_means = [np.mean(tensions) for tensions in tension_data['role_tensions'].values() if tensions]

        if len(role_means) <= 1:
            return 0.0

        # Sort values
        sorted_means = np.sort(role_means)
        n = len(sorted_means)

        # Calculate Gini coefficient
        cumsum = np.cumsum(sorted_means)
        gini = (n + 1 - 2 * np.sum(cumsum) / cumsum[-1]) / n

        return float(gini)

    def _calculate_concentration_index(self, tension_data: Dict[str, Any]) -> float:
        """Calculate concentration index of tension distribution."""
        if not tension_data['role_tensions']:
            return 0.0

        role_means = [np.mean(tensions) for tensions in tension_data['role_tensions'].values() if tensions]

        if not role_means:
            return 0.0

        # Concentration index = (max - mean) / (max - min)
        mean_tension = np.mean(role_means)
        max_tension = np.max(role_means)
        min_tension = np.min(role_means)

        if max_tension == min_tension:
            return 0.0

        concentration = (max_tension - mean_tension) / (max_tension - min_tension)

        return float(concentration)

    def _analyze_distribution_characteristics(self, tension_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze characteristics of tension distribution."""
        characteristics = {
            'distribution_type': 'unknown',
            'modality': 'unimodal',
            'symmetry': 'symmetric',
            'outlier_count': 0,
            'stability_index': 0.0,
            'volatility_index': 0.0
        }

        if not tension_data['total_tension']:
            return characteristics

        total_tension = np.array(tension_data['total_tension'])

        # Distribution type classification
        skewness = stats.skew(total_tension)
        kurtosis = stats.kurtosis(total_tension)

        if abs(skewness) < 0.5 and abs(kurtosis) < 0.5:
            characteristics['distribution_type'] = 'normal'
        elif skewness > 1.0:
            characteristics['distribution_type'] = 'right_skewed'
        elif skewness < -1.0:
            characteristics['distribution_type'] = 'left_skewed'
        elif kurtosis > 1.0:
            characteristics['distribution_type'] = 'heavy_tailed'
        else:
            characteristics['distribution_type'] = 'light_tailed'

        # Symmetry analysis
        if abs(skewness) < 0.5:
            characteristics['symmetry'] = 'symmetric'
        elif skewness > 0:
            characteristics['symmetry'] = 'right_skewed'
        else:
            characteristics['symmetry'] = 'left_skewed'

        # Outlier detection
        q75, q25 = np.percentile(total_tension, [75, 25])
        iqr = q75 - q25
        outlier_threshold = q75 + 1.5 * iqr
        characteristics['outlier_count'] = int(np.sum(total_tension > outlier_threshold))

        # Stability and volatility indices
        if len(total_tension) > 1:
            # Stability: inverse of coefficient of variation
            cv = np.std(total_tension) / np.mean(total_tension)
            characteristics['stability_index'] = 1.0 / (1.0 + cv)

            # Volatility: rate of change
            changes = np.abs(np.diff(total_tension))
            characteristics['volatility_index'] = float(np.mean(changes))

        return characteristics

    def _analyze_temporal_patterns(self, tension_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze temporal patterns in tension data."""
        temporal_patterns = {
            'trend_analysis': {},
            'cyclical_patterns': {},
            'seasonal_components': {},
            'change_point_detection': [],
            'autocorrelation': {},
            'spectral_analysis': {}
        }

        if len(tension_data['total_tension']) < 10:
            return temporal_patterns

        total_tension = np.array(tension_data['total_tension'])

        # Trend analysis
        if len(total_tension) >= 5:
            try:
                trend_slope, trend_intercept = np.polyfit(range(len(total_tension)), total_tension, 1)
                temporal_patterns['trend_analysis'] = {
                    'slope': float(trend_slope),
                    'intercept': float(trend_intercept),
                    'trend_direction': 'increasing' if trend_slope > 0.01 else 'decreasing' if trend_slope < -0.01 else 'stable',
                    'trend_strength': abs(trend_slope) * len(total_tension)
                }
            except:
                temporal_patterns['trend_analysis'] = {'slope': 0.0, 'trend_direction': 'unknown'}

        # Change point detection (simplified)
        if len(total_tension) >= 20:
            # Simple threshold-based change point detection
            mean_tension = np.mean(total_tension)
            std_tension = np.std(total_tension)

            change_threshold = mean_tension + 2 * std_tension
            change_points = []

            for i in range(1, len(total_tension)):
                if (total_tension[i] > change_threshold and total_tension[i-1] <= change_threshold) or \
                   (total_tension[i] < change_threshold and total_tension[i-1] >= change_threshold):
                    change_points.append(i)

            temporal_patterns['change_point_detection'] = change_points

        # Autocorrelation analysis
        if len(total_tension) >= 10:
            autocorr = []
            for lag in range(1, min(10, len(total_tension)//2)):
                corr = np.corrcoef(total_tension[:-lag], total_tension[lag:])[0, 1]
                autocorr.append(float(corr))

            temporal_patterns['autocorrelation'] = {
                'lags': list(range(1, len(autocorr) + 1)),
                'correlations': autocorr,
                'significant_lags': [i+1 for i, corr in enumerate(autocorr) if abs(corr) > 0.5]
            }

        return temporal_patterns

    def _analyze_spatial_distribution(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Analyze spatial distribution of tension across system components."""
        spatial_distribution = {
            'component_tensions': {},
            'tension_gradients': {},
            'hotspots': [],
            'coldspots': [],
            'flow_patterns': {},
            'network_centrality': {}
        }

        # Component tensions
        for role_id, role_state in simulation_state.role_states.items():
            spatial_distribution['component_tensions'][f"role_{role_id}"] = role_state.tension_contribution

        for obl_id, obl_state in simulation_state.obligation_states.items():
            spatial_distribution['component_tensions'][f"obligation_{obl_id}"] = obl_state.tension_generated

        for ctx_id, ctx_state in simulation_state.context_states.items():
            spatial_distribution['component_tensions'][f"context_{ctx_id}"] = ctx_state.current_intensity * ctx_state.pressure_level

        spatial_distribution['component_tensions']['actor'] = simulation_state.actor_state.current_tension

        # Identify hotspots and coldspots
        if spatial_distribution['component_tensions']:
            tensions = list(spatial_distribution['component_tensions'].values())
            tension_threshold = np.percentile(tensions, 75)  # Top 25% are hotspots
            cold_threshold = np.percentile(tensions, 25)    # Bottom 25% are coldspots

            spatial_distribution['hotspots'] = [
                comp for comp, tension in spatial_distribution['component_tensions'].items()
                if tension >= tension_threshold
            ]

            spatial_distribution['coldspots'] = [
                comp for comp, tension in spatial_distribution['component_tensions'].items()
                if tension <= cold_threshold
            ]

        return spatial_distribution

    def _perform_cluster_analysis(self, tension_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform cluster analysis on tension data."""
        self.performance_metrics["clustering_operations"] += 1

        cluster_analysis = {
            'cluster_count': 0,
            'cluster_centers': [],
            'cluster_labels': [],
            'cluster_sizes': [],
            'silhouette_score': 0.0,
            'cluster_characteristics': {}
        }

        # Prepare data for clustering
        if not tension_data['role_tensions']:
            return cluster_analysis

        # Create feature matrix from role tensions over time
        role_ids = list(tension_data['role_tensions'].keys())
        time_points = len(tension_data['total_tension'])

        if time_points < 5:  # Need minimum data for clustering
            return cluster_analysis

        # Create feature vectors for each role
        feature_matrix = []
        valid_role_ids = []

        for role_id in role_ids:
            role_tensions = tension_data['role_tensions'][role_id]
            if len(role_tensions) == time_points:
                # Calculate statistical features for each role
                features = [
                    np.mean(role_tensions),
                    np.std(role_tensions),
                    np.max(role_tensions),
                    np.min(role_tensions),
                    stats.skew(role_tensions) if len(role_tensions) > 2 else 0,
                    len([t for t in role_tensions if t > np.mean(role_tensions)]) / len(role_tensions)  # High tension ratio
                ]
                feature_matrix.append(features)
                valid_role_ids.append(role_id)

        if len(feature_matrix) < 3:  # Need at least 3 points for clustering
            return cluster_analysis

        # Standardize features
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(feature_matrix)

        # Perform K-means clustering
        n_clusters = min(3, len(feature_matrix) // 2)  # Adaptive cluster count
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(scaled_features)

        cluster_analysis['cluster_count'] = n_clusters
        cluster_analysis['cluster_centers'] = kmeans.cluster_centers_.tolist()
        cluster_analysis['cluster_labels'] = cluster_labels.tolist()

        # Calculate cluster sizes
        unique_labels, counts = np.unique(cluster_labels, return_counts=True)
        cluster_analysis['cluster_sizes'] = counts.tolist()

        # Characterize clusters
        for cluster_id in range(n_clusters):
            cluster_mask = cluster_labels == cluster_id
            cluster_features = scaled_features[cluster_mask]

            if len(cluster_features) > 0:
                cluster_analysis['cluster_characteristics'][cluster_id] = {
                    'size': int(np.sum(cluster_mask)),
                    'avg_tension': float(np.mean(cluster_features[:, 0])),
                    'variability': float(np.mean(cluster_features[:, 1])),
                    'role_ids': [valid_role_ids[i] for i in range(len(valid_role_ids)) if cluster_labels[i] == cluster_id]
                }

        return cluster_analysis

    def _generate_predictive_insights(self, tension_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate predictive insights from tension data."""
        self.performance_metrics["predictive_analyses"] += 1

        predictive_insights = {
            'short_term_forecast': [],
            'trend_extrapolation': {},
            'critical_threshold_predictions': [],
            'pattern_based_predictions': {},
            'confidence_intervals': {}
        }

        if len(tension_data['total_tension']) < 5:
            return predictive_insights

        total_tension = np.array(tension_data['total_tension'])

        # Short-term forecast using simple exponential smoothing
        if len(total_tension) >= 3:
            alpha = 0.3
            forecast_values = []
            current_forecast = total_tension[-1]

            for step in range(1, 6):  # 5-step forecast
                current_forecast = alpha * total_tension[-1] + (1 - alpha) * current_forecast
                forecast_values.append(float(current_forecast))

            predictive_insights['short_term_forecast'] = forecast_values

        # Trend extrapolation
        if len(total_tension) >= 5:
            try:
                slope, intercept = np.polyfit(range(len(total_tension)), total_tension, 1)
                predictive_insights['trend_extrapolation'] = {
                    'slope': float(slope),
                    'intercept': float(intercept),
                    'predicted_next_5': [float(intercept + slope * (len(total_tension) + i)) for i in range(1, 6)],
                    'trend_confidence': 0.7
                }
            except:
                predictive_insights['trend_extrapolation'] = {'slope': 0.0, 'trend_confidence': 0.0}

        # Critical threshold predictions
        mean_tension = np.mean(total_tension)
        std_tension = np.std(total_tension)

        critical_thresholds = [
            mean_tension + 2 * std_tension,  # High tension
            mean_tension + 3 * std_tension   # Critical tension
        ]

        for i, threshold in enumerate(critical_thresholds):
            # Predict when threshold will be reached
            if predictive_insights['trend_extrapolation']:
                slope = predictive_insights['trend_extrapolation']['slope']
                if slope > 0:
                    steps_to_threshold = (threshold - total_tension[-1]) / slope
                    if steps_to_threshold > 0:
                        predictive_insights['critical_threshold_predictions'].append({
                            'threshold_level': float(threshold),
                            'severity': 'high' if i == 0 else 'critical',
                            'predicted_steps': int(steps_to_threshold),
                            'probability': min(1.0, 1.0 / (1.0 + steps_to_threshold))
                        })

        return predictive_insights

    def _generate_visualization_data(self, tension_data: Dict[str, Any],
                                   simulation_state: SimulationState) -> Dict[str, Any]:
        """Generate data for tension distribution visualizations."""
        self.performance_metrics["visualization_generations"] += 1

        visualization_data = {
            'heatmap_data': {},
            'timeline_data': {},
            'distribution_plot_data': {},
            'network_graph_data': {},
            'radar_chart_data': {}
        }

        # Timeline data for tension evolution
        visualization_data['timeline_data'] = {
            'timestamps': tension_data['timestamps'],
            'total_tension': tension_data['total_tension'],
            'actor_tension': tension_data['actor_tension']
        }

        # Distribution plot data
        if tension_data['role_tensions']:
            latest_role_tensions = {}
            for role_id, tensions in tension_data['role_tensions'].items():
                if tensions:
                    latest_role_tensions[f"Role {role_id}"] = tensions[-1]

            visualization_data['distribution_plot_data'] = {
                'role_tensions': latest_role_tensions,
                'labels': list(latest_role_tensions.keys()),
                'values': list(latest_role_tensions.values())
            }

        # Heatmap data (simplified)
        visualization_data['heatmap_data'] = {
            'x_labels': [f"Step {i}" for i in tension_data['timestamps'][-20:]],
            'y_labels': [f"Role {rid}" for rid in tension_data['role_tensions'].keys()],
            'values': [tension_data['role_tensions'][rid][-20:] if len(tension_data['role_tensions'][rid]) >= 20
                      else tension_data['role_tensions'][rid] + [0] * (20 - len(tension_data['role_tensions'][rid]))
                      for rid in tension_data['role_tensions'].keys()]
        }

        # Network graph data
        visualization_data['network_graph_data'] = self._generate_network_graph_data(simulation_state)

        # Radar chart data for component comparison
        visualization_data['radar_chart_data'] = {
            'categories': ['Tension Contribution', 'Stability', 'Load Level', 'Activation'],
            'datasets': []
        }

        for role_id, role_state in simulation_state.role_states.items():
            visualization_data['radar_chart_data']['datasets'].append({
                'label': f"Role {role_id}",
                'values': [
                    role_state.tension_contribution,
                    role_state.stability_index,
                    role_state.current_load / role_state.max_load if role_state.max_load > 0 else 0,
                    role_state.activation_level
                ]
            })

        return visualization_data

    def _generate_network_graph_data(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Generate network graph data for tension relationships."""
        network_data = {
            'nodes': [],
            'edges': []
        }

        # Add nodes
        for role_id, role_state in simulation_state.role_states.items():
            network_data['nodes'].append({
                'id': f"role_{role_id}",
                'label': f"Role {role_id}",
                'type': 'role',
                'tension': role_state.tension_contribution,
                'size': 10 + role_state.tension_contribution * 20
            })

        for obl_id, obl_state in simulation_state.obligation_states.items():
            network_data['nodes'].append({
                'id': f"obligation_{obl_id}",
                'label': f"Obligation {obl_id}",
                'type': 'obligation',
                'tension': obl_state.tension_generated,
                'size': 8 + obl_state.tension_generated * 15
            })

        network_data['nodes'].append({
            'id': 'actor',
            'label': 'Actor',
            'type': 'actor',
            'tension': simulation_state.actor_state.current_tension,
            'size': 15 + simulation_state.actor_state.current_tension * 10
        })

        # Add edges based on relationships
        for obl_id, obl_state in simulation_state.obligation_states.items():
            for role_id in obl_state.assigned_roles:
                network_data['edges'].append({
                    'source': f"role_{role_id}",
                    'target': f"obligation_{obl_id}",
                    'weight': obl_state.load_distribution.get(role_id, 0.0),
                    'type': 'assignment'
                })

        # Add tension flow edges (simplified)
        for role_id, role_state in simulation_state.role_states.items():
            if role_state.tension_contribution > 0.1:
                network_data['edges'].append({
                    'source': f"role_{role_id}",
                    'target': 'actor',
                    'weight': role_state.tension_contribution,
                    'type': 'tension_flow'
                })

        return network_data

    def compare_distributions(self, distribution1: Dict[str, Any],
                            distribution2: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare two tension distributions for differences and similarities.

        Args:
            distribution1: First distribution analysis
            distribution2: Second distribution analysis

        Returns:
            Comparative analysis results
        """
        self.performance_metrics["comparative_analyses"] += 1

        comparison = {
            'similarity_score': 0.0,
            'key_differences': [],
            'distribution_shift': {},
            'pattern_changes': {},
            'statistical_comparison': {}
        }

        # Compare statistical summaries
        stats1 = distribution1.get('statistical_summary', {})
        stats2 = distribution2.get('statistical_summary', {})

        if stats1.get('total_tension') and stats2.get('total_tension'):
            mean1 = stats1['total_tension']['mean']
            mean2 = stats2['total_tension']['mean']
            std1 = stats1['total_tension']['std_dev']
            std2 = stats2['total_tension']['std_dev']

            # Statistical comparison
            comparison['statistical_comparison'] = {
                'mean_difference': mean2 - mean1,
                'std_difference': std2 - std1,
                'relative_mean_change': (mean2 - mean1) / mean1 if mean1 != 0 else 0.0,
                'distribution_overlap': self._calculate_distribution_overlap(stats1['total_tension'], stats2['total_tension'])
            }

            # Key differences
            if abs(mean2 - mean1) > std1:
                comparison['key_differences'].append('significant_mean_shift')

            if abs(std2 - std1) > std1 * 0.5:
                comparison['key_differences'].append('volatility_change')

        # Calculate overall similarity score
        differences = len(comparison['key_differences'])
        comparison['similarity_score'] = max(0.0, 1.0 - differences * 0.2)

        return comparison

    def _calculate_distribution_overlap(self, dist1_stats: Dict[str, float],
                                      dist2_stats: Dict[str, float]) -> float:
        """Calculate overlap between two distributions."""
        mean1, std1 = dist1_stats['mean'], dist1_stats['std_dev']
        mean2, std2 = dist2_stats['mean'], dist2_stats['std_dev']

        # Simplified overlap calculation using normal distributions
        if std1 == 0 and std2 == 0:
            return 1.0 if mean1 == mean2 else 0.0

        # Calculate overlap coefficient
        sigma_sum_sq = std1**2 + std2**2
        if sigma_sum_sq == 0:
            return 1.0

        mean_diff_sq = (mean1 - mean2)**2
        overlap = np.exp(-mean_diff_sq / (2 * sigma_sum_sq))

        return float(overlap)

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
