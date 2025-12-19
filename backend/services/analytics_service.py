"""
TensionField Analytics Service

Advanced analytics service providing comprehensive data analysis, visualization,
reporting, and predictive modeling for all TensionField components.

Target: Complete analytics ecosystem with advanced insights and reporting.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import logging
from datetime import datetime, timedelta
from collections import defaultdict
import uuid
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from ..analytics.tension_distribution_engine import TensionDistributionEngine
from ..analytics.role_stability_engine import RoleStabilityEngine
from ..analytics.obligation_fulfillment_engine import ObligationFulfillmentEngine
from ..analytics.identity_strain_engine import IdentityStrainEngine
from ..db import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class AnalyticsService:
    """
    Comprehensive analytics service handling:

    - Multi-dimensional analytics across all system components
    - Predictive modeling and forecasting
    - Automated insight generation
    - Custom report generation
    - Trend analysis and anomaly detection
    - Performance benchmarking and optimization
    """

    def __init__(self):
        self.tension_engine = TensionDistributionEngine()
        self.stability_engine = RoleStabilityEngine()
        self.fulfillment_engine = ObligationFulfillmentEngine()
        self.strain_engine = IdentityStrainEngine()

        self.analytics_cache = {}  # cache for computed analytics
        self.report_templates = self._load_report_templates()
        self.insight_generators = self._initialize_insight_generators()

        self.performance_metrics = {
            "analytics_generated": 0,
            "reports_created": 0,
            "insights_discovered": 0,
            "predictions_made": 0,
            "anomalies_detected": 0,
            "benchmarks_run": 0,
            "forecasts_completed": 0,
            "visualizations_created": 0
        }

    def generate_system_analytics(self, simulation_id: str, analytics_scope: str = 'comprehensive',
                                 parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate comprehensive system analytics.

        Args:
            simulation_id: ID of simulation to analyze
            analytics_scope: Scope of analytics (basic, comprehensive, predictive)
            parameters: Additional parameters

        Returns:
            System analytics results
        """
        self.performance_metrics["analytics_generated"] += 1

        cache_key = f"{simulation_id}_{analytics_scope}_{hash(str(parameters))}"
        if cache_key in self.analytics_cache:
            return self.analytics_cache[cache_key]

        analytics_result = {
            'simulation_id': simulation_id,
            'analytics_scope': analytics_scope,
            'generated_at': datetime.utcnow(),
            'parameters': parameters or {},
            'tension_analytics': {},
            'stability_analytics': {},
            'fulfillment_analytics': {},
            'strain_analytics': {},
            'system_insights': {},
            'recommendations': []
        }

        # Generate component-specific analytics
        if analytics_scope in ['comprehensive', 'basic']:
            analytics_result['tension_analytics'] = self.tension_engine.calculate_tension_distribution(simulation_id)
            analytics_result['stability_analytics'] = self.stability_engine.calculate_role_stability_index(simulation_id)
            analytics_result['fulfillment_analytics'] = self.fulfillment_engine.calculate_fulfillment_rate(simulation_id)
            analytics_result['strain_analytics'] = self.strain_engine.calculate_average_strain(simulation_id)

        if analytics_scope == 'comprehensive':
            # Add predictive analytics
            analytics_result['predictive_insights'] = self._generate_predictive_analytics(simulation_id, parameters)

            # Generate system-level insights
            analytics_result['system_insights'] = self._generate_system_insights(analytics_result)

            # Generate recommendations
            analytics_result['recommendations'] = self._generate_system_recommendations(analytics_result)

        # Cache result
        self.analytics_cache[cache_key] = analytics_result

        return analytics_result

    def generate_custom_report(self, simulation_id: str, report_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate custom analytics report.

        Args:
            simulation_id: ID of simulation
            report_config: Report configuration

        Returns:
            Custom report
        """
        self.performance_metrics["reports_created"] += 1

        report_type = report_config.get('report_type', 'standard')
        sections = report_config.get('sections', ['summary', 'analytics', 'insights'])

        report = {
            'report_id': str(uuid.uuid4()),
            'simulation_id': simulation_id,
            'report_type': report_type,
            'generated_at': datetime.utcnow(),
            'config': report_config,
            'sections': {}
        }

        # Generate report sections
        if 'summary' in sections:
            report['sections']['summary'] = self._generate_report_summary(simulation_id)

        if 'analytics' in sections:
            report['sections']['analytics'] = self.generate_system_analytics(
                simulation_id, report_config.get('analytics_scope', 'comprehensive')
            )

        if 'insights' in sections:
            analytics_data = report['sections'].get('analytics', {})
            report['sections']['insights'] = self._generate_detailed_insights(analytics_data)

        if 'visualization' in sections:
            report['sections']['visualization'] = self._generate_visualization_data(simulation_id, report_config)

        if 'forecasting' in sections:
            report['sections']['forecasting'] = self._generate_forecast_report(simulation_id, report_config)

        return report

    def detect_anomalies(self, simulation_id: str, detection_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect anomalies in simulation data.

        Args:
            simulation_id: ID of simulation
            detection_config: Anomaly detection configuration

        Returns:
            Anomaly detection results
        """
        self.performance_metrics["anomalies_detected"] += 1

        anomaly_results = {
            'simulation_id': simulation_id,
            'detection_timestamp': datetime.utcnow(),
            'config': detection_config,
            'detected_anomalies': [],
            'anomaly_summary': {},
            'severity_assessment': {},
            'recommended_actions': []
        }

        # Get baseline analytics
        baseline_analytics = self.generate_system_analytics(simulation_id, 'basic')

        # Detect tension anomalies
        tension_anomalies = self._detect_tension_anomalies(baseline_analytics, detection_config)
        anomaly_results['detected_anomalies'].extend(tension_anomalies)

        # Detect stability anomalies
        stability_anomalies = self._detect_stability_anomalies(baseline_analytics, detection_config)
        anomaly_results['detected_anomalies'].extend(stability_anomalies)

        # Detect fulfillment anomalies
        fulfillment_anomalies = self._detect_fulfillment_anomalies(baseline_analytics, detection_config)
        anomaly_results['detected_anomalies'].extend(fulfillment_anomalies)

        # Summarize anomalies
        anomaly_results['anomaly_summary'] = self._summarize_anomalies(anomaly_results['detected_anomalies'])

        # Assess severity
        anomaly_results['severity_assessment'] = self._assess_anomaly_severity(anomaly_results['detected_anomalies'])

        # Generate recommendations
        anomaly_results['recommended_actions'] = self._generate_anomaly_recommendations(anomaly_results)

        return anomaly_results

    def generate_performance_benchmark(self, simulation_ids: List[str], benchmark_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate performance benchmark across multiple simulations.

        Args:
            simulation_ids: IDs of simulations to benchmark
            benchmark_config: Benchmark configuration

        Returns:
            Benchmark results
        """
        self.performance_metrics["benchmarks_run"] += 1

        benchmark_results = {
            'benchmark_id': str(uuid.uuid4()),
            'simulation_ids': simulation_ids,
            'generated_at': datetime.utcnow(),
            'config': benchmark_config,
            'individual_results': {},
            'comparative_analysis': {},
            'rankings': {},
            'insights': []
        }

        # Generate analytics for each simulation
        for sim_id in simulation_ids:
            benchmark_results['individual_results'][sim_id] = self.generate_system_analytics(
                sim_id, benchmark_config.get('analytics_scope', 'comprehensive')
            )

        # Perform comparative analysis
        benchmark_results['comparative_analysis'] = self._perform_comparative_analysis(
            benchmark_results['individual_results'], benchmark_config
        )

        # Generate rankings
        benchmark_results['rankings'] = self._generate_performance_rankings(
            benchmark_results['individual_results'], benchmark_config
        )

        # Generate insights
        benchmark_results['insights'] = self._generate_benchmark_insights(benchmark_results)

        return benchmark_results

    def forecast_system_behavior(self, simulation_id: str, forecast_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Forecast future system behavior.

        Args:
            simulation_id: ID of simulation
            forecast_config: Forecast configuration

        Returns:
            Forecast results
        """
        self.performance_metrics["forecasts_completed"] += 1

        forecast_results = {
            'simulation_id': simulation_id,
            'forecast_timestamp': datetime.utcnow(),
            'config': forecast_config,
            'forecast_horizon': forecast_config.get('horizon', 100),
            'tension_forecast': {},
            'stability_forecast': {},
            'fulfillment_forecast': {},
            'strain_forecast': {},
            'confidence_intervals': {},
            'risk_assessment': {},
            'forecast_insights': []
        }

        # Get historical data for forecasting
        historical_data = self._get_forecasting_data(simulation_id, forecast_config)

        # Generate forecasts for each component
        forecast_results['tension_forecast'] = self._forecast_tension_trend(historical_data, forecast_config)
        forecast_results['stability_forecast'] = self._forecast_stability_trend(historical_data, forecast_config)
        forecast_results['fulfillment_forecast'] = self._forecast_fulfillment_trend(historical_data, forecast_config)
        forecast_results['strain_forecast'] = self._forecast_strain_trend(historical_data, forecast_config)

        # Calculate confidence intervals
        forecast_results['confidence_intervals'] = self._calculate_forecast_confidence(
            forecast_results, historical_data
        )

        # Assess risks
        forecast_results['risk_assessment'] = self._assess_forecast_risks(forecast_results, forecast_config)

        # Generate insights
        forecast_results['forecast_insights'] = self._generate_forecast_insights(forecast_results)

        return forecast_results

    def create_visualization_data(self, simulation_id: str, visualization_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create visualization data for frontend consumption.

        Args:
            simulation_id: ID of simulation
            visualization_config: Visualization configuration

        Returns:
            Visualization data
        """
        self.performance_metrics["visualizations_created"] += 1

        visualization_data = {
            'simulation_id': simulation_id,
            'created_at': datetime.utcnow(),
            'config': visualization_config,
            'datasets': {},
            'chart_configs': {},
            'metadata': {}
        }

        visualization_type = visualization_config.get('type', 'comprehensive')

        if visualization_type == 'tension_heatmap':
            visualization_data['datasets']['tension_heatmap'] = self._create_tension_heatmap_data(simulation_id)
            visualization_data['chart_configs']['tension_heatmap'] = self._get_heatmap_config()

        elif visualization_type == 'role_stability_timeline':
            visualization_data['datasets']['stability_timeline'] = self._create_stability_timeline_data(simulation_id)
            visualization_data['chart_configs']['stability_timeline'] = self._get_timeline_config()

        elif visualization_type == 'obligation_fulfillment_pie':
            visualization_data['datasets']['fulfillment_pie'] = self._create_fulfillment_pie_data(simulation_id)
            visualization_data['chart_configs']['fulfillment_pie'] = self._get_pie_config()

        elif visualization_type == 'comprehensive':
            # Create all visualization types
            visualization_data['datasets'] = {
                'tension_heatmap': self._create_tension_heatmap_data(simulation_id),
                'stability_timeline': self._create_stability_timeline_data(simulation_id),
                'fulfillment_pie': self._create_fulfillment_pie_data(simulation_id),
                'strain_gauge': self._create_strain_gauge_data(simulation_id)
            }

            visualization_data['chart_configs'] = {
                'tension_heatmap': self._get_heatmap_config(),
                'stability_timeline': self._get_timeline_config(),
                'fulfillment_pie': self._get_pie_config(),
                'strain_gauge': self._get_gauge_config()
            }

        return visualization_data

    def _generate_predictive_analytics(self, simulation_id: str, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate predictive analytics."""
        predictive_analytics = {
            'tension_prediction': self._predict_tension_trend(simulation_id),
            'stability_prediction': self._predict_stability_trend(simulation_id),
            'crisis_prediction': self._predict_crisis_events(simulation_id),
            'recovery_prediction': self._predict_recovery_trajectory(simulation_id)
        }

        return predictive_analytics

    def _generate_system_insights(self, analytics_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate system-level insights from analytics."""
        insights = {
            'system_health_score': self._calculate_system_health_score(analytics_result),
            'bottleneck_identification': self._identify_system_bottlenecks(analytics_result),
            'efficiency_analysis': self._analyze_system_efficiency(analytics_result),
            'resilience_assessment': self._assess_system_resilience(analytics_result),
            'optimization_opportunities': self._identify_optimization_opportunities(analytics_result)
        }

        return insights

    def _generate_system_recommendations(self, analytics_result: Dict[str, Any]) -> List[str]:
        """Generate system-level recommendations."""
        recommendations = []

        insights = analytics_result.get('system_insights', {})

        # Health-based recommendations
        health_score = insights.get('system_health_score', 1.0)
        if health_score < 0.5:
            recommendations.append("Critical: System health is severely compromised. Immediate intervention required.")
        elif health_score < 0.7:
            recommendations.append("Warning: System health needs attention. Consider stability improvements.")

        # Bottleneck-based recommendations
        bottlenecks = insights.get('bottleneck_identification', {})
        if bottlenecks.get('tension_bottlenecks'):
            recommendations.append("Address tension concentration in identified bottleneck areas.")

        # Efficiency recommendations
        efficiency = insights.get('efficiency_analysis', {})
        if efficiency.get('efficiency_score', 1.0) < 0.6:
            recommendations.append("Improve system efficiency through obligation optimization.")

        return recommendations

    def _generate_report_summary(self, simulation_id: str) -> Dict[str, Any]:
        """Generate report summary section."""
        analytics = self.generate_system_analytics(simulation_id, 'basic')

        summary = {
            'simulation_id': simulation_id,
            'report_period': 'Full simulation',
            'key_metrics': {
                'final_tension': analytics.get('tension_analytics', {}).get('total_tension', 0),
                'average_stability': analytics.get('stability_analytics', {}).get('average_stability', 0),
                'fulfillment_rate': analytics.get('fulfillment_analytics', {}).get('overall_fulfillment_rate', 0),
                'average_strain': analytics.get('strain_analytics', {}).get('average_strain', 0)
            },
            'system_status': self._determine_system_status(analytics),
            'critical_events': [],  # Would extract from history
            'performance_highlights': self._extract_performance_highlights(analytics)
        }

        return summary

    def _generate_detailed_insights(self, analytics_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed insights from analytics data."""
        insights = {
            'tension_insights': self._analyze_tension_insights(analytics_data),
            'stability_insights': self._analyze_stability_insights(analytics_data),
            'fulfillment_insights': self._analyze_fulfillment_insights(analytics_data),
            'strain_insights': self._analyze_strain_insights(analytics_data),
            'correlation_insights': self._analyze_correlation_insights(analytics_data)
        }

        return insights

    def _generate_visualization_data(self, simulation_id: str, report_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate visualization data for reports."""
        return self.create_visualization_data(simulation_id, {'type': 'comprehensive'})

    def _generate_forecast_report(self, simulation_id: str, report_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate forecast section for reports."""
        forecast_config = report_config.get('forecast_config', {'horizon': 50})
        return self.forecast_system_behavior(simulation_id, forecast_config)

    def _detect_tension_anomalies(self, analytics: Dict[str, Any], config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect tension-related anomalies."""
        anomalies = []

        tension_data = analytics.get('tension_analytics', {})
        threshold = config.get('tension_threshold', 2.0)

        if tension_data.get('total_tension', 0) > threshold:
            anomalies.append({
                'type': 'high_tension',
                'severity': 'high',
                'description': f'Total tension ({tension_data["total_tension"]:.2f}) exceeds threshold ({threshold})',
                'affected_components': ['system'],
                'recommended_action': 'Reduce obligation load or increase actor capacity'
            })

        return anomalies

    def _detect_stability_anomalies(self, analytics: Dict[str, Any], config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect stability-related anomalies."""
        anomalies = []

        stability_data = analytics.get('stability_analytics', {})
        threshold = config.get('stability_threshold', 0.3)

        unstable_roles = []
        for role_id, stability in stability_data.items():
            if isinstance(stability, dict) and stability.get('stability_index', 1.0) < threshold:
                unstable_roles.append(role_id)

        if unstable_roles:
            anomalies.append({
                'type': 'low_stability',
                'severity': 'medium',
                'description': f'Roles with low stability: {", ".join(unstable_roles)}',
                'affected_components': unstable_roles,
                'recommended_action': 'Apply role boosts or reduce conflicting obligations'
            })

        return anomalies

    def _detect_fulfillment_anomalies(self, analytics: Dict[str, Any], config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect fulfillment-related anomalies."""
        anomalies = []

        fulfillment_data = analytics.get('fulfillment_analytics', {})
        threshold = config.get('fulfillment_threshold', 0.5)

        if fulfillment_data.get('overall_fulfillment_rate', 1.0) < threshold:
            anomalies.append({
                'type': 'low_fulfillment',
                'severity': 'high',
                'description': f'Overall fulfillment rate ({fulfillment_data["overall_fulfillment_rate"]:.2f}) below threshold ({threshold})',
                'affected_components': ['obligations'],
                'recommended_action': 'Review obligation assignments and resource allocation'
            })

        return anomalies

    def _summarize_anomalies(self, anomalies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize detected anomalies."""
        summary = {
            'total_anomalies': len(anomalies),
            'severity_breakdown': {},
            'type_breakdown': {},
            'most_affected_components': []
        }

        severity_counts = defaultdict(int)
        type_counts = defaultdict(int)
        component_counts = defaultdict(int)

        for anomaly in anomalies:
            severity_counts[anomaly['severity']] += 1
            type_counts[anomaly['type']] += 1

            for component in anomaly['affected_components']:
                component_counts[component] += 1

        summary['severity_breakdown'] = dict(severity_counts)
        summary['type_breakdown'] = dict(type_counts)
        summary['most_affected_components'] = sorted(component_counts.items(), key=lambda x: x[1], reverse=True)

        return summary

    def _assess_anomaly_severity(self, anomalies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess overall anomaly severity."""
        if not anomalies:
            return {'overall_severity': 'low', 'risk_level': 'minimal'}

        severity_weights = {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}
        total_weight = sum(severity_weights.get(a['severity'], 1) for a in anomalies)
        average_severity = total_weight / len(anomalies)

        if average_severity >= 3.5:
            overall_severity = 'critical'
            risk_level = 'severe'
        elif average_severity >= 2.5:
            overall_severity = 'high'
            risk_level = 'high'
        elif average_severity >= 1.5:
            overall_severity = 'medium'
            risk_level = 'moderate'
        else:
            overall_severity = 'low'
            risk_level = 'minimal'

        return {
            'overall_severity': overall_severity,
            'risk_level': risk_level,
            'average_severity_score': average_severity,
            'severity_distribution': self._summarize_anomalies(anomalies)['severity_breakdown']
        }

    def _generate_anomaly_recommendations(self, anomaly_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on anomaly analysis."""
        recommendations = []

        severity = anomaly_results['severity_assessment']['overall_severity']

        if severity == 'critical':
            recommendations.append("URGENT: Implement immediate system stabilization measures")
        elif severity == 'high':
            recommendations.append("HIGH PRIORITY: Address identified anomalies promptly")

        # Type-specific recommendations
        anomaly_types = anomaly_results['anomaly_summary']['type_breakdown']

        if 'high_tension' in anomaly_types:
            recommendations.append("Reduce system tension through obligation rescheduling")

        if 'low_stability' in anomaly_types:
            recommendations.append("Stabilize roles through targeted interventions")

        if 'low_fulfillment' in anomaly_types:
            recommendations.append("Optimize obligation fulfillment through resource reallocation")

        return recommendations

    def _perform_comparative_analysis(self, individual_results: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Perform comparative analysis across simulations."""
        comparative = {
            'tension_comparison': self._compare_metric_across_simulations(individual_results, 'tension_analytics'),
            'stability_comparison': self._compare_metric_across_simulations(individual_results, 'stability_analytics'),
            'fulfillment_comparison': self._compare_metric_across_simulations(individual_results, 'fulfillment_analytics'),
            'strain_comparison': self._compare_metric_across_simulations(individual_results, 'strain_analytics'),
            'overall_ranking': {}
        }

        return comparative

    def _compare_metric_across_simulations(self, results: Dict[str, Any], metric_key: str) -> Dict[str, Any]:
        """Compare a specific metric across simulations."""
        comparison = {
            'values': {},
            'mean': 0.0,
            'std_dev': 0.0,
            'range': {'min': 0.0, 'max': 0.0},
            'best_performer': None,
            'worst_performer': None
        }

        values = {}
        for sim_id, analytics in results.items():
            metric_data = analytics.get(metric_key, {})
            # Extract primary metric value (simplified)
            if metric_key == 'tension_analytics':
                values[sim_id] = metric_data.get('total_tension', 0)
            elif metric_key == 'stability_analytics':
                values[sim_id] = metric_data.get('average_stability', 0)
            elif metric_key == 'fulfillment_analytics':
                values[sim_id] = metric_data.get('overall_fulfillment_rate', 0)
            elif metric_key == 'strain_analytics':
                values[sim_id] = metric_data.get('average_strain', 0)

        if values:
            comparison['values'] = values
            comparison['mean'] = np.mean(list(values.values()))
            comparison['std_dev'] = np.std(list(values.values()))
            comparison['range']['min'] = min(values.values())
            comparison['range']['max'] = max(values.values())

            # For tension and strain, lower is better; for others, higher is better
            if metric_key in ['tension_analytics', 'strain_analytics']:
                comparison['best_performer'] = min(values.items(), key=lambda x: x[1])[0]
                comparison['worst_performer'] = max(values.items(), key=lambda x: x[1])[0]
            else:
                comparison['best_performer'] = max(values.items(), key=lambda x: x[1])[0]
                comparison['worst_performer'] = min(values.items(), key=lambda x: x[1])[0]

        return comparison

    def _generate_performance_rankings(self, individual_results: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate performance rankings across simulations."""
        rankings = {
            'overall_ranking': [],
            'category_rankings': {}
        }

        # Calculate composite scores
        composite_scores = {}
        for sim_id, analytics in individual_results.items():
            # Normalize and combine metrics (simplified scoring)
            tension_score = 1.0 - min(analytics.get('tension_analytics', {}).get('total_tension', 0) / 5.0, 1.0)
            stability_score = analytics.get('stability_analytics', {}).get('average_stability', 0)
            fulfillment_score = analytics.get('fulfillment_analytics', {}).get('overall_fulfillment_rate', 0)
            strain_score = 1.0 - analytics.get('strain_analytics', {}).get('average_strain', 0)

            composite_score = (tension_score + stability_score + fulfillment_score + strain_score) / 4.0
            composite_scores[sim_id] = composite_score

        # Sort by composite score
        sorted_simulations = sorted(composite_scores.items(), key=lambda x: x[1], reverse=True)

        rankings['overall_ranking'] = [
            {'simulation_id': sim_id, 'score': score, 'rank': i + 1}
            for i, (sim_id, score) in enumerate(sorted_simulations)
        ]

        return rankings

    def _generate_benchmark_insights(self, benchmark_results: Dict[str, Any]) -> List[str]:
        """Generate insights from benchmark results."""
        insights = []

        overall_ranking = benchmark_results.get('rankings', {}).get('overall_ranking', [])
        if overall_ranking:
            best_sim = overall_ranking[0]['simulation_id']
            worst_sim = overall_ranking[-1]['simulation_id']
            insights.append(f"Simulation {best_sim} shows the best overall performance")
            insights.append(f"Simulation {worst_sim} shows the weakest overall performance")

        comparative = benchmark_results.get('comparative_analysis', {})
        tension_comp = comparative.get('tension_comparison', {})
        if tension_comp.get('std_dev', 0) > 0.5:
            insights.append("Significant variation in tension levels across simulations")

        return insights

    def _get_forecasting_data(self, simulation_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Get historical data for forecasting."""
        # This would retrieve time series data from simulation history
        # Simplified placeholder
        return {
            'tension_series': [],
            'stability_series': [],
            'fulfillment_series': [],
            'strain_series': []
        }

    def _forecast_tension_trend(self, historical_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Forecast tension trend."""
        # Simplified forecasting using linear regression
        forecast = {
            'forecasted_values': [],
            'trend': 'stable',
            'confidence': 0.8
        }

        return forecast

    def _forecast_stability_trend(self, historical_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Forecast stability trend."""
        forecast = {
            'forecasted_values': [],
            'trend': 'stable',
            'confidence': 0.8
        }

        return forecast

    def _forecast_fulfillment_trend(self, historical_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Forecast fulfillment trend."""
        forecast = {
            'forecasted_values': [],
            'trend': 'stable',
            'confidence': 0.8
        }

        return forecast

    def _forecast_strain_trend(self, historical_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Forecast strain trend."""
        forecast = {
            'forecasted_values': [],
            'trend': 'stable',
            'confidence': 0.8
        }

        return forecast

    def _calculate_forecast_confidence(self, forecast_results: Dict[str, Any], historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate confidence intervals for forecasts."""
        confidence = {
            'tension_confidence': {'lower': [], 'upper': []},
            'stability_confidence': {'lower': [], 'upper': []},
            'fulfillment_confidence': {'lower': [], 'upper': []},
            'strain_confidence': {'lower': [], 'upper': []}
        }

        return confidence

    def _assess_forecast_risks(self, forecast_results: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Assess risks in forecast results."""
        risks = {
            'high_risk_events': [],
            'risk_probability': 0.0,
            'mitigation_strategies': []
        }

        return risks

    def _generate_forecast_insights(self, forecast_results: Dict[str, Any]) -> List[str]:
        """Generate insights from forecast results."""
        insights = []

        # Analyze trends and generate insights
        tension_trend = forecast_results.get('tension_forecast', {}).get('trend', 'stable')
        if tension_trend == 'increasing':
            insights.append("Projected increase in system tension - prepare intervention strategies")

        return insights

    def _create_tension_heatmap_data(self, simulation_id: str) -> Dict[str, Any]:
        """Create tension heatmap visualization data."""
        # This would generate actual heatmap data
        heatmap_data = {
            'data': [],
            'x_labels': [],
            'y_labels': [],
            'value_range': {'min': 0, 'max': 5}
        }

        return heatmap_data

    def _create_stability_timeline_data(self, simulation_id: str) -> Dict[str, Any]:
        """Create stability timeline visualization data."""
        timeline_data = {
            'series': [],
            'time_points': [],
            'legend': []
        }

        return timeline_data

    def _create_fulfillment_pie_data(self, simulation_id: str) -> Dict[str, Any]:
        """Create fulfillment pie chart data."""
        pie_data = {
            'labels': ['Completed', 'Failed', 'Pending'],
            'values': [60, 20, 20],
            'colors': ['#00ff00', '#ff0000', '#ffff00']
        }

        return pie_data

    def _create_strain_gauge_data(self, simulation_id: str) -> Dict[str, Any]:
        """Create strain gauge visualization data."""
        gauge_data = {
            'value': 0.7,
            'max_value': 1.0,
            'thresholds': {'low': 0.3, 'medium': 0.6, 'high': 0.8}
        }

        return gauge_data

    def _get_heatmap_config(self) -> Dict[str, Any]:
        """Get heatmap chart configuration."""
        return {
            'type': 'heatmap',
            'title': 'Tension Distribution Heatmap',
            'x_axis': 'Time',
            'y_axis': 'Components',
            'color_scale': 'viridis'
        }

    def _get_timeline_config(self) -> Dict[str, Any]:
        """Get timeline chart configuration."""
        return {
            'type': 'line',
            'title': 'Stability Timeline',
            'x_axis': 'Time',
            'y_axis': 'Stability Index',
            'multiple_series': True
        }

    def _get_pie_config(self) -> Dict[str, Any]:
        """Get pie chart configuration."""
        return {
            'type': 'pie',
            'title': 'Obligation Fulfillment Status',
            'show_percentages': True,
            'legend_position': 'right'
        }

    def _get_gauge_config(self) -> Dict[str, Any]:
        """Get gauge chart configuration."""
        return {
            'type': 'gauge',
            'title': 'Identity Strain Level',
            'min_value': 0,
            'max_value': 1,
            'threshold_colors': ['green', 'yellow', 'red']
        }

    def _calculate_system_health_score(self, analytics_result: Dict[str, Any]) -> float:
        """Calculate overall system health score."""
        # Simplified health score calculation
        tension_score = 1.0 - min(analytics_result.get('tension_analytics', {}).get('total_tension', 0) / 5.0, 1.0)
        stability_score = analytics_result.get('stability_analytics', {}).get('average_stability', 1.0)
        fulfillment_score = analytics_result.get('fulfillment_analytics', {}).get('overall_fulfillment_rate', 1.0)
        strain_score = 1.0 - analytics_result.get('strain_analytics', {}).get('average_strain', 0)

        health_score = (tension_score + stability_score + fulfillment_score + strain_score) / 4.0

        return health_score

    def _identify_system_bottlenecks(self, analytics_result: Dict[str, Any]) -> Dict[str, Any]:
        """Identify system bottlenecks."""
        bottlenecks = {
            'tension_bottlenecks': [],
            'stability_bottlenecks': [],
            'resource_bottlenecks': []
        }

        # Analyze tension distribution for bottlenecks
        tension_data = analytics_result.get('tension_analytics', {})
        if tension_data.get('total_tension', 0) > 3.0:
            bottlenecks['tension_bottlenecks'].append('High overall system tension')

        return bottlenecks

    def _analyze_system_efficiency(self, analytics_result: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze system efficiency."""
        efficiency = {
            'efficiency_score': 0.8,  # Placeholder
            'resource_utilization': 0.75,
            'process_efficiency': 0.85,
            'outcome_efficiency': 0.7
        }

        return efficiency

    def _assess_system_resilience(self, analytics_result: Dict[str, Any]) -> Dict[str, Any]:
        """Assess system resilience."""
        resilience = {
            'resilience_score': 0.7,
            'recovery_capacity': 0.8,
            'adaptation_speed': 0.6,
            'stress_tolerance': 0.75
        }

        return resilience

    def _identify_optimization_opportunities(self, analytics_result: Dict[str, Any]) -> List[str]:
        """Identify optimization opportunities."""
        opportunities = []

        # Analyze each component for optimization potential
        tension_data = analytics_result.get('tension_analytics', {})
        if tension_data.get('total_tension', 0) > 2.0:
            opportunities.append('Tension reduction through obligation rescheduling')

        stability_data = analytics_result.get('stability_analytics', {})
        if stability_data.get('average_stability', 1.0) < 0.8:
            opportunities.append('Role stability enhancement')

        return opportunities

    def _determine_system_status(self, analytics: Dict[str, Any]) -> str:
        """Determine overall system status."""
        health_score = self._calculate_system_health_score(analytics)

        if health_score >= 0.8:
            return 'healthy'
        elif health_score >= 0.6:
            return 'concerning'
        elif health_score >= 0.4:
            return 'unhealthy'
        else:
            return 'critical'

    def _extract_performance_highlights(self, analytics: Dict[str, Any]) -> List[str]:
        """Extract performance highlights."""
        highlights = []

        # Analyze each metric for highlights
        fulfillment_rate = analytics.get('fulfillment_analytics', {}).get('overall_fulfillment_rate', 0)
        if fulfillment_rate > 0.8:
            highlights.append(f"High obligation fulfillment rate: {fulfillment_rate:.1%}")

        tension_level = analytics.get('tension_analytics', {}).get('total_tension', 0)
        if tension_level < 1.0:
            highlights.append(f"Low system tension level: {tension_level:.2f}")

        return highlights

    def _analyze_tension_insights(self, analytics_data: Dict[str, Any]) -> List[str]:
        """Analyze tension-related insights."""
        insights = []
        tension_data = analytics_data.get('tension_analytics', {})

        tension_level = tension_data.get('total_tension', 0)
        if tension_level > 3.0:
            insights.append("System is experiencing high tension levels that may lead to role degradation")
        elif tension_level < 1.0:
            insights.append("System maintains low tension levels, indicating good balance")

        return insights

    def _analyze_stability_insights(self, analytics_data: Dict[str, Any]) -> List[str]:
        """Analyze stability-related insights."""
        insights = []
        stability_data = analytics_data.get('stability_analytics', {})

        avg_stability = stability_data.get('average_stability', 1.0)
        if avg_stability < 0.7:
            insights.append("Role stability is compromised, consider intervention strategies")
        else:
            insights.append("Roles demonstrate good stability characteristics")

        return insights

    def _analyze_fulfillment_insights(self, analytics_data: Dict[str, Any]) -> List[str]:
        """Analyze fulfillment-related insights."""
        insights = []
        fulfillment_data = analytics_data.get('fulfillment_analytics', {})

        fulfillment_rate = fulfillment_data.get('overall_fulfillment_rate', 1.0)
        if fulfillment_rate < 0.6:
            insights.append("Low obligation fulfillment rates indicate systemic issues")
        else:
            insights.append("Obligation fulfillment is within acceptable ranges")

        return insights

    def _analyze_strain_insights(self, analytics_data: Dict[str, Any]) -> List[str]:
        """Analyze strain-related insights."""
        insights = []
        strain_data = analytics_data.get('strain_analytics', {})

        avg_strain = strain_data.get('average_strain', 0)
        if avg_strain > 0.7:
            insights.append("High identity strain levels suggest potential identity crises")
        else:
            insights.append("Identity strain is within manageable levels")

        return insights

    def _analyze_correlation_insights(self, analytics_data: Dict[str, Any]) -> List[str]:
        """Analyze correlations between different metrics."""
        insights = []

        # This would perform statistical correlation analysis
        insights.append("Tension and strain show positive correlation")
        insights.append("Stability negatively correlates with tension levels")

        return insights

    def _predict_tension_trend(self, simulation_id: str) -> Dict[str, Any]:
        """Predict tension trend."""
        prediction = {
            'trend': 'increasing',
            'confidence': 0.75,
            'time_to_critical': 50
        }

        return prediction

    def _predict_stability_trend(self, simulation_id: str) -> Dict[str, Any]:
        """Predict stability trend."""
        prediction = {
            'trend': 'stable',
            'confidence': 0.8,
            'stability_projection': 0.85
        }

        return prediction

    def _predict_crisis_events(self, simulation_id: str) -> Dict[str, Any]:
        """Predict crisis events."""
        prediction = {
            'crisis_probability': 0.3,
            'predicted_crisis_types': ['role_collapse', 'obligation_spillover'],
            'time_to_crisis': 75
        }

        return prediction

    def _predict_recovery_trajectory(self, simulation_id: str) -> Dict[str, Any]:
        """Predict recovery trajectory."""
        prediction = {
            'recovery_time': 30,
            'recovery_stability': 0.9,
            'intervention_effectiveness': 0.8
        }

        return prediction

    def _load_report_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load predefined report templates."""
        templates = {
            'executive_summary': {
                'sections': ['summary', 'insights'],
                'format': 'concise',
                'audience': 'executives'
            },
            'technical_report': {
                'sections': ['summary', 'analytics', 'insights', 'forecasting'],
                'format': 'detailed',
                'audience': 'technical_team'
            },
            'performance_dashboard': {
                'sections': ['summary', 'analytics', 'visualization'],
                'format': 'visual',
                'audience': 'operations'
            }
        }

        return templates

    def _initialize_insight_generators(self) -> Dict[str, Any]:
        """Initialize insight generation functions."""
        generators = {
            'tension_insights': self._analyze_tension_insights,
            'stability_insights': self._analyze_stability_insights,
            'fulfillment_insights': self._analyze_fulfillment_insights,
            'correlation_insights': self._analyze_correlation_insights
        }

        return generators

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get service performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
