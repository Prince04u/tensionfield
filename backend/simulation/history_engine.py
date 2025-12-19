"""
TensionField History Engine

Comprehensive simulation history management and analysis engine.

Target: Advanced history tracking, replay, analysis, and archiving.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union, Iterator
import numpy as np
import logging
from datetime import datetime, timedelta
from collections import defaultdict, deque
import json
import gzip
import uuid
import hashlib

from ..db import SimulationHistory, SimulationSnapshot
from ..config import config

logger = logging.getLogger(__name__)


class HistoryEngine:
    """
    Comprehensive simulation history management engine handling:

    - History recording and storage
    - Replay functionality
    - Historical analysis and pattern detection
    - Archive management and compression
    - Historical data querying and filtering
    - Timeline reconstruction
    """

    def __init__(self):
        self.history_store = defaultdict(list)  # simulation_id -> list of history entries
        self.archive_store = {}  # archive_id -> archived data
        self.replay_cache = {}  # simulation_id -> replay data
        self.analysis_cache = {}  # cache for analysis results
        self.compression_enabled = True

        # Configuration
        self.max_history_per_simulation = getattr(config, 'max_history_per_simulation', 10000)
        self.archive_threshold = getattr(config, 'archive_threshold', 5000)
        self.compression_level = getattr(config, 'compression_level', 6)

        self.performance_metrics = {
            "history_entries_stored": 0,
            "archives_created": 0,
            "replays_generated": 0,
            "analyses_performed": 0,
            "queries_executed": 0,
            "compression_operations": 0
        }

    def record_history_entry(self, simulation_id: str, entry_type: str,
                           entry_data: Dict[str, Any], timestamp: Optional[datetime] = None) -> str:
        """
        Record a history entry for a simulation.

        Args:
            simulation_id: ID of the simulation
            entry_type: Type of history entry (timestep, event, snapshot, etc.)
            entry_data: History entry data
            timestamp: Timestamp for the entry

        Returns:
            Entry ID
        """
        if timestamp is None:
            timestamp = datetime.utcnow()

        entry_id = str(uuid.uuid4())
        history_entry = {
            'entry_id': entry_id,
            'simulation_id': simulation_id,
            'entry_type': entry_type,
            'timestamp': timestamp,
            'data': entry_data,
            'metadata': self._generate_entry_metadata(entry_data)
        }

        # Add to history store
        self.history_store[simulation_id].append(history_entry)
        self.performance_metrics["history_entries_stored"] += 1

        # Check if archiving needed
        if len(self.history_store[simulation_id]) > self.archive_threshold:
            self._archive_old_entries(simulation_id)

        return entry_id

    def _generate_entry_metadata(self, entry_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate metadata for a history entry."""
        metadata = {
            'data_size': len(json.dumps(entry_data)),
            'data_hash': hashlib.md5(json.dumps(entry_data, sort_keys=True).encode()).hexdigest(),
            'field_count': len(entry_data),
            'array_fields': [k for k, v in entry_data.items() if isinstance(v, (list, tuple))],
            'numeric_fields': [k for k, v in entry_data.items() if isinstance(v, (int, float))]
        }

        # Add type-specific metadata
        if 'tension' in entry_data:
            metadata['has_tension_data'] = True
        if 'roles' in entry_data:
            metadata['role_count'] = len(entry_data['roles'])
        if 'obligations' in entry_data:
            metadata['obligation_count'] = len(entry_data['obligations'])

        return metadata

    def get_simulation_history(self, simulation_id: str, filters: Optional[Dict[str, Any]] = None,
                             limit: Optional[int] = None, offset: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve history entries for a simulation with optional filtering.

        Args:
            simulation_id: ID of the simulation
            filters: Optional filters to apply
            limit: Maximum number of entries to return
            offset: Offset for pagination

        Returns:
            Filtered history entries
        """
        self.performance_metrics["queries_executed"] += 1

        if simulation_id not in self.history_store:
            return []

        entries = self.history_store[simulation_id]

        # Apply filters
        if filters:
            entries = self._apply_filters(entries, filters)

        # Apply pagination
        if offset:
            entries = entries[offset:]
        if limit:
            entries = entries[:limit]

        return entries

    def _apply_filters(self, entries: List[Dict[str, Any]], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Apply filters to history entries."""
        filtered_entries = []

        for entry in entries:
            include_entry = True

            # Entry type filter
            if 'entry_type' in filters:
                if entry['entry_type'] not in filters['entry_type']:
                    include_entry = False

            # Time range filter
            if 'start_time' in filters and entry['timestamp'] < filters['start_time']:
                include_entry = False
            if 'end_time' in filters and entry['timestamp'] > filters['end_time']:
                include_entry = False

            # Data content filters
            if 'data_filters' in filters:
                for filter_key, filter_value in filters['data_filters'].items():
                    if filter_key in entry['data']:
                        entry_value = entry['data'][filter_key]
                        if isinstance(filter_value, dict):
                            # Range filter
                            if 'min' in filter_value and entry_value < filter_value['min']:
                                include_entry = False
                            if 'max' in filter_value and entry_value > filter_value['max']:
                                include_entry = False
                        elif entry_value != filter_value:
                            include_entry = False

            if include_entry:
                filtered_entries.append(entry)

        return filtered_entries

    def create_replay(self, simulation_id: str, start_step: Optional[int] = None,
                     end_step: Optional[int] = None, step_interval: int = 1) -> Dict[str, Any]:
        """
        Create a replay of simulation history.

        Args:
            simulation_id: ID of the simulation
            start_step: Starting step for replay
            end_step: Ending step for replay
            step_interval: Interval between replay steps

        Returns:
            Replay data
        """
        self.performance_metrics["replays_generated"] += 1

        replay_id = str(uuid.uuid4())
        replay_data = {
            'replay_id': replay_id,
            'simulation_id': simulation_id,
            'created_at': datetime.utcnow(),
            'parameters': {
                'start_step': start_step,
                'end_step': end_step,
                'step_interval': step_interval
            },
            'timeline': [],
            'metadata': {}
        }

        # Get relevant history entries
        filters = {'entry_type': ['timestep', 'snapshot']}
        if start_step is not None or end_step is not None:
            # Add step-based filtering if needed
            pass

        history_entries = self.get_simulation_history(simulation_id, filters)

        # Build timeline
        timeline = []
        current_step = 0

        for entry in sorted(history_entries, key=lambda x: x['timestamp']):
            # Extract step information
            step = entry['data'].get('step', current_step)
            current_step = step

            if start_step is not None and step < start_step:
                continue
            if end_step is not None and step > end_step:
                continue
            if step % step_interval != 0:
                continue

            timeline_entry = {
                'step': step,
                'timestamp': entry['timestamp'],
                'data': entry['data'],
                'entry_id': entry['entry_id']
            }
            timeline.append(timeline_entry)

        replay_data['timeline'] = timeline
        replay_data['metadata'] = {
            'total_steps': len(timeline),
            'duration': self._calculate_replay_duration(timeline),
            'data_points': sum(len(entry['data']) for entry in timeline)
        }

        # Cache replay
        self.replay_cache[replay_id] = replay_data

        return replay_data

    def _calculate_replay_duration(self, timeline: List[Dict[str, Any]]) -> float:
        """Calculate total duration of replay timeline."""
        if not timeline:
            return 0.0

        start_time = timeline[0]['timestamp']
        end_time = timeline[-1]['timestamp']

        return (end_time - start_time).total_seconds()

    def replay_step(self, replay_id: str, current_step: int) -> Optional[Dict[str, Any]]:
        """
        Get data for a specific step in a replay.

        Args:
            replay_id: ID of the replay
            current_step: Current step to retrieve

        Returns:
            Step data or None if not found
        """
        if replay_id not in self.replay_cache:
            return None

        replay_data = self.replay_cache[replay_id]
        timeline = replay_data['timeline']

        # Find step in timeline
        for timeline_entry in timeline:
            if timeline_entry['step'] == current_step:
                return timeline_entry

        return None

    def analyze_history(self, simulation_id: str, analysis_type: str,
                       parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Perform historical analysis on simulation data.

        Args:
            simulation_id: ID of the simulation
            analysis_type: Type of analysis to perform
            parameters: Analysis parameters

        Returns:
            Analysis results
        """
        self.performance_metrics["analyses_performed"] += 1

        analysis_key = f"{simulation_id}_{analysis_type}_{hash(str(parameters))}"
        if analysis_key in self.analysis_cache:
            return self.analysis_cache[analysis_key]

        analysis_result = {
            'analysis_type': analysis_type,
            'simulation_id': simulation_id,
            'performed_at': datetime.utcnow(),
            'parameters': parameters or {},
            'results': {},
            'insights': []
        }

        # Get relevant history data
        history_entries = self.get_simulation_history(simulation_id)

        if not history_entries:
            analysis_result['results'] = {'error': 'No history data available'}
            return analysis_result

        # Perform analysis based on type
        if analysis_type == 'tension_analysis':
            analysis_result['results'] = self._analyze_tension_patterns(history_entries, parameters)
        elif analysis_type == 'role_stability':
            analysis_result['results'] = self._analyze_role_stability(history_entries, parameters)
        elif analysis_type == 'obligation_fulfillment':
            analysis_result['results'] = self._analyze_obligation_fulfillment(history_entries, parameters)
        elif analysis_type == 'conflict_patterns':
            analysis_result['results'] = self._analyze_conflict_patterns(history_entries, parameters)
        elif analysis_type == 'identity_strain':
            analysis_result['results'] = self._analyze_identity_strain(history_entries, parameters)
        elif analysis_type == 'performance_trends':
            analysis_result['results'] = self._analyze_performance_trends(history_entries, parameters)
        else:
            analysis_result['results'] = {'error': f'Unknown analysis type: {analysis_type}'}

        # Generate insights
        analysis_result['insights'] = self._generate_analysis_insights(analysis_result['results'], analysis_type)

        # Cache result
        self.analysis_cache[analysis_key] = analysis_result

        return analysis_result

    def _analyze_tension_patterns(self, history_entries: List[Dict[str, Any]],
                                parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze tension patterns over time."""
        tension_data = []

        for entry in history_entries:
            if 'tension' in entry['data']:
                tension_data.append({
                    'step': entry['data'].get('step', 0),
                    'tension': entry['data']['tension'],
                    'timestamp': entry['timestamp']
                })

        if not tension_data:
            return {'error': 'No tension data found'}

        # Calculate statistics
        tension_values = [d['tension'] for d in tension_data]
        analysis = {
            'total_points': len(tension_data),
            'mean_tension': float(np.mean(tension_values)),
            'max_tension': float(np.max(tension_values)),
            'min_tension': float(np.min(tension_values)),
            'tension_range': float(np.max(tension_values) - np.min(tension_values)),
            'tension_std': float(np.std(tension_values))
        }

        # Trend analysis
        if len(tension_data) >= 3:
            steps = [d['step'] for d in tension_data]
            tensions = [d['tension'] for d in tension_data]

            # Linear trend
            slope, intercept = np.polyfit(steps, tensions, 1)
            analysis['trend_slope'] = float(slope)
            analysis['trend_direction'] = 'increasing' if slope > 0.01 else 'decreasing' if slope < -0.01 else 'stable'

            # Volatility
            returns = np.diff(tensions) / tensions[:-1]
            analysis['volatility'] = float(np.std(returns)) if len(returns) > 0 else 0.0

        # Peak analysis
        peaks = self._find_peaks(tension_values)
        analysis['tension_peaks'] = peaks
        analysis['peak_count'] = len(peaks)

        return analysis

    def _find_peaks(self, data: List[float], threshold: float = 0.1) -> List[Dict[str, Any]]:
        """Find peaks in data series."""
        peaks = []
        if len(data) < 3:
            return peaks

        for i in range(1, len(data) - 1):
            if data[i] > data[i-1] + threshold and data[i] > data[i+1] + threshold:
                peaks.append({
                    'index': i,
                    'value': data[i],
                    'step': i  # Assuming step corresponds to index
                })

        return peaks

    def _analyze_role_stability(self, history_entries: List[Dict[str, Any]],
                               parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze role stability patterns."""
        role_data = defaultdict(list)

        for entry in history_entries:
            if 'roles' in entry['data']:
                step = entry['data'].get('step', 0)
                for role_id, role_info in entry['data']['roles'].items():
                    role_data[role_id].append({
                        'step': step,
                        'activation': role_info.get('activation', 0),
                        'stability': role_info.get('stability', 1.0),
                        'load': role_info.get('load', 0)
                    })

        if not role_data:
            return {'error': 'No role data found'}

        analysis = {
            'role_count': len(role_data),
            'role_stability_scores': {},
            'activation_patterns': {},
            'load_distribution': {}
        }

        for role_id, data_points in role_data.items():
            activations = [d['activation'] for d in data_points]
            stabilities = [d['stability'] for d in data_points]
            loads = [d['load'] for d in data_points]

            analysis['role_stability_scores'][role_id] = {
                'mean_activation': float(np.mean(activations)),
                'activation_variance': float(np.var(activations)),
                'mean_stability': float(np.mean(stabilities)),
                'stability_trend': float(np.polyfit([d['step'] for d in data_points], stabilities, 1)[0]),
                'max_load': float(np.max(loads)),
                'average_load': float(np.mean(loads))
            }

            # Activation pattern analysis
            analysis['activation_patterns'][role_id] = self._analyze_activation_pattern(activations)

        return analysis

    def _analyze_activation_pattern(self, activations: List[float]) -> Dict[str, Any]:
        """Analyze activation pattern for a role."""
        if not activations:
            return {}

        pattern = {
            'total_activation_time': sum(1 for a in activations if a > 0.1),
            'peak_activation': float(np.max(activations)),
            'average_activation': float(np.mean(activations)),
            'activation_volatility': float(np.std(activations))
        }

        # Pattern classification
        if pattern['average_activation'] > 0.8:
            pattern['pattern_type'] = 'highly_active'
        elif pattern['average_activation'] > 0.5:
            pattern['pattern_type'] = 'moderately_active'
        elif pattern['total_activation_time'] / len(activations) > 0.3:
            pattern['pattern_type'] = 'intermittently_active'
        else:
            pattern['pattern_type'] = 'minimally_active'

        return pattern

    def _analyze_obligation_fulfillment(self, history_entries: List[Dict[str, Any]],
                                       parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze obligation fulfillment patterns."""
        obligation_data = defaultdict(list)

        for entry in history_entries:
            if 'obligations' in entry['data']:
                step = entry['data'].get('step', 0)
                for obl_id, obl_info in entry['data']['obligations'].items():
                    obligation_data[obl_id].append({
                        'step': step,
                        'completion': obl_info.get('completion', 0),
                        'status': obl_info.get('status', 'unknown'),
                        'tension_generated': obl_info.get('tension', 0)
                    })

        if not obligation_data:
            return {'error': 'No obligation data found'}

        analysis = {
            'obligation_count': len(obligation_data),
            'fulfillment_rates': {},
            'completion_timelines': {},
            'failure_patterns': {}
        }

        for obl_id, data_points in obligation_data.items():
            completions = [d['completion'] for d in data_points]
            statuses = [d['status'] for d in data_points]

            # Fulfillment analysis
            final_completion = completions[-1] if completions else 0
            completion_steps = sum(1 for c in completions if c >= 1.0)
            total_steps = len(completions)

            analysis['fulfillment_rates'][obl_id] = {
                'final_completion': float(final_completion),
                'completion_rate': completion_steps / total_steps if total_steps > 0 else 0,
                'average_progress': float(np.mean(completions)),
                'completion_speed': float(np.polyfit(range(len(completions)), completions, 1)[0]) if len(completions) > 1 else 0
            }

            # Status analysis
            status_counts = defaultdict(int)
            for status in statuses:
                status_counts[status] += 1

            analysis['completion_timelines'][obl_id] = {
                'total_steps': total_steps,
                'completed_steps': status_counts.get('completed', 0),
                'failed_steps': status_counts.get('failed', 0),
                'active_steps': status_counts.get('active', 0)
            }

        return analysis

    def _analyze_conflict_patterns(self, history_entries: List[Dict[str, Any]],
                                 parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze conflict patterns."""
        conflict_data = []

        for entry in history_entries:
            if 'conflicts' in entry['data']:
                step = entry['data'].get('step', 0)
                conflicts = entry['data']['conflicts']
                conflict_data.append({
                    'step': step,
                    'conflict_count': len(conflicts),
                    'active_conflicts': [c for c in conflicts if c.get('status') == 'active'],
                    'resolved_conflicts': [c for c in conflicts if c.get('status') == 'resolved']
                })

        if not conflict_data:
            return {'error': 'No conflict data found'}

        analysis = {
            'total_steps': len(conflict_data),
            'conflict_frequency': {},
            'conflict_resolution': {},
            'conflict_intensity': {}
        }

        # Conflict frequency analysis
        conflict_counts = [d['conflict_count'] for d in conflict_data]
        analysis['conflict_frequency'] = {
            'mean_conflicts_per_step': float(np.mean(conflict_counts)),
            'max_conflicts_per_step': int(np.max(conflict_counts)),
            'total_conflicts': sum(conflict_counts),
            'conflict_variance': float(np.var(conflict_counts))
        }

        # Resolution analysis
        active_counts = [len(d['active_conflicts']) for d in conflict_data]
        resolved_counts = [len(d['resolved_conflicts']) for d in conflict_data]

        analysis['conflict_resolution'] = {
            'average_active_conflicts': float(np.mean(active_counts)),
            'average_resolved_conflicts': float(np.mean(resolved_counts)),
            'resolution_rate': float(np.mean(resolved_counts) / max(np.mean(active_counts), 1))
        }

        return analysis

    def _analyze_identity_strain(self, history_entries: List[Dict[str, Any]],
                                parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze identity strain patterns."""
        strain_data = []

        for entry in history_entries:
            step = entry['data'].get('step', 0)
            strain_info = entry['data'].get('identity_strain', {})
            if strain_info:
                strain_data.append({
                    'step': step,
                    'strain_level': strain_info.get('level', 0),
                    'coherence': strain_info.get('coherence', 1.0),
                    'components': strain_info.get('components', {})
                })

        if not strain_data:
            return {'error': 'No identity strain data found'}

        analysis = {
            'total_measurements': len(strain_data),
            'strain_statistics': {},
            'coherence_analysis': {},
            'strain_components': {}
        }

        # Strain statistics
        strain_levels = [d['strain_level'] for d in strain_data]
        coherence_levels = [d['coherence'] for d in strain_data]

        analysis['strain_statistics'] = {
            'mean_strain': float(np.mean(strain_levels)),
            'max_strain': float(np.max(strain_levels)),
            'strain_trend': float(np.polyfit([d['step'] for d in strain_data], strain_levels, 1)[0]),
            'strain_volatility': float(np.std(strain_levels))
        }

        analysis['coherence_analysis'] = {
            'mean_coherence': float(np.mean(coherence_levels)),
            'coherence_trend': float(np.polyfit([d['step'] for d in strain_data], coherence_levels, 1)[0]),
            'coherence_stability': float(np.std(coherence_levels))
        }

        return analysis

    def _analyze_performance_trends(self, history_entries: List[Dict[str, Any]],
                                   parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze overall performance trends."""
        performance_data = []

        for entry in history_entries:
            step = entry['data'].get('step', 0)
            performance_data.append({
                'step': step,
                'tension': entry['data'].get('tension', 0),
                'role_stability': entry['data'].get('role_stability', 1.0),
                'obligation_completion': entry['data'].get('obligation_completion_rate', 0),
                'identity_coherence': entry['data'].get('identity_coherence', 1.0),
                'system_efficiency': entry['data'].get('system_efficiency', 0.5)
            })

        if not performance_data:
            return {'error': 'No performance data found'}

        analysis = {
            'total_steps': len(performance_data),
            'performance_metrics': {},
            'trends': {},
            'correlations': {}
        }

        # Calculate trends for each metric
        metrics = ['tension', 'role_stability', 'obligation_completion', 'identity_coherence', 'system_efficiency']
        steps = [d['step'] for d in performance_data]

        for metric in metrics:
            values = [d[metric] for d in performance_data]
            analysis['performance_metrics'][metric] = {
                'mean': float(np.mean(values)),
                'trend': float(np.polyfit(steps, values, 1)[0]),
                'volatility': float(np.std(values))
            }

        # Calculate correlations
        for i, metric1 in enumerate(metrics):
            for metric2 in metrics[i+1:]:
                values1 = [d[metric1] for d in performance_data]
                values2 = [d[metric2] for d in performance_data]
                correlation = np.corrcoef(values1, values2)[0, 1]
                analysis['correlations'][f'{metric1}_vs_{metric2}'] = float(correlation)

        return analysis

    def _generate_analysis_insights(self, results: Dict[str, Any], analysis_type: str) -> List[str]:
        """Generate insights from analysis results."""
        insights = []

        if 'error' in results:
            insights.append(f"Analysis failed: {results['error']}")
            return insights

        if analysis_type == 'tension_analysis':
            tension_results = results
            if 'trend_direction' in tension_results:
                direction = tension_results['trend_direction']
                insights.append(f"Tension showed {direction} trend over time")

            if tension_results.get('volatility', 0) > 0.5:
                insights.append("High tension volatility indicates unstable system dynamics")

            peak_count = tension_results.get('peak_count', 0)
            if peak_count > 0:
                insights.append(f"Identified {peak_count} significant tension peaks")

        elif analysis_type == 'role_stability':
            stability_results = results
            unstable_roles = []
            for role_id, stability in stability_results.get('role_stability_scores', {}).items():
                if stability.get('activation_variance', 0) > 0.3:
                    unstable_roles.append(role_id)

            if unstable_roles:
                insights.append(f"Roles with unstable activation: {', '.join(unstable_roles)}")

        elif analysis_type == 'obligation_fulfillment':
            fulfillment_results = results
            low_completion = []
            for obl_id, fulfillment in fulfillment_results.get('fulfillment_rates', {}).items():
                if fulfillment.get('final_completion', 0) < 0.5:
                    low_completion.append(obl_id)

            if low_completion:
                insights.append(f"Obligations with low completion: {', '.join(low_completion)}")

        elif analysis_type == 'performance_trends':
            trend_results = results
            concerning_trends = []
            positive_trends = []

            for metric, data in trend_results.get('performance_metrics', {}).items():
                trend = data.get('trend', 0)
                if metric == 'tension' and trend > 0.01:
                    concerning_trends.append(f"increasing {metric}")
                elif metric in ['role_stability', 'obligation_completion', 'identity_coherence'] and trend < -0.01:
                    concerning_trends.append(f"declining {metric}")
                elif trend > 0.01:
                    positive_trends.append(f"improving {metric}")

            if concerning_trends:
                insights.append(f"Concerning trends: {', '.join(concerning_trends)}")
            if positive_trends:
                insights.append(f"Positive trends: {', '.join(positive_trends)}")

        return insights

    def _archive_old_entries(self, simulation_id: str):
        """Archive old history entries to manage memory."""
        if simulation_id not in self.history_store:
            return

        history_entries = self.history_store[simulation_id]
        if len(history_entries) <= self.max_history_per_simulation:
            return

        # Sort by timestamp and keep most recent entries
        sorted_entries = sorted(history_entries, key=lambda x: x['timestamp'], reverse=True)
        recent_entries = sorted_entries[:self.max_history_per_simulation // 2]
        old_entries = sorted_entries[self.max_history_per_simulation // 2:]

        # Create archive
        archive_id = str(uuid.uuid4())
        archive_data = {
            'archive_id': archive_id,
            'simulation_id': simulation_id,
            'created_at': datetime.utcnow(),
            'entry_count': len(old_entries),
            'data': old_entries
        }

        # Compress if enabled
        if self.compression_enabled:
            compressed_data = self._compress_data(json.dumps(archive_data))
            archive_data['compressed'] = True
            archive_data['data'] = compressed_data
            self.performance_metrics["compression_operations"] += 1

        self.archive_store[archive_id] = archive_data
        self.performance_metrics["archives_created"] += 1

        # Update history store with only recent entries
        self.history_store[simulation_id] = recent_entries

    def _compress_data(self, data: str) -> bytes:
        """Compress data using gzip."""
        return gzip.compress(data.encode('utf-8'), compresslevel=self.compression_level)

    def _decompress_data(self, compressed_data: bytes) -> str:
        """Decompress gzip compressed data."""
        return gzip.decompress(compressed_data).decode('utf-8')

    def get_archive_info(self, archive_id: str) -> Optional[Dict[str, Any]]:
        """Get information about an archive."""
        if archive_id not in self.archive_store:
            return None

        archive_info = self.archive_store[archive_id].copy()
        archive_info.pop('data', None)  # Don't return the actual data

        return archive_info

    def restore_archive(self, archive_id: str) -> Optional[List[Dict[str, Any]]]:
        """Restore entries from an archive."""
        if archive_id not in self.archive_store:
            return None

        archive_data = self.archive_store[archive_id]

        if archive_data.get('compressed'):
            decompressed = self._decompress_data(archive_data['data'])
            archive_data = json.loads(decompressed)

        return archive_data.get('data', [])

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def cleanup_old_data(self, retention_days: int = 30):
        """
        Clean up old history data and archives.

        Args:
            retention_days: Number of days to retain data
        """
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)

        # Clean history entries
        for simulation_id in list(self.history_store.keys()):
            original_count = len(self.history_store[simulation_id])
            self.history_store[simulation_id] = [
                entry for entry in self.history_store[simulation_id]
                if entry['timestamp'] > cutoff_date
            ]

            removed_count = original_count - len(self.history_store[simulation_id])
            if removed_count > 0:
                logger.info(f"Cleaned {removed_count} old entries for simulation {simulation_id}")

        # Clean archives
        for archive_id in list(self.archive_store.keys()):
            archive = self.archive_store[archive_id]
            if archive['created_at'] < cutoff_date:
                del self.archive_store[archive_id]
                logger.info(f"Removed old archive {archive_id}")

        # Clean analysis cache
        self.analysis_cache.clear()
