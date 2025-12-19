"""
TensionField Actor Service

High-level service layer for actor management operations, providing
comprehensive actor lifecycle management, state tracking, and analytics.

Target: Complete actor management with advanced capabilities.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import logging
from datetime import datetime
from collections import defaultdict
import uuid

from ..core.actor_engine import ActorEngine
from ..db import Actor
from ..schemas import ActorCreate, Actor as ActorSchema
from ..db import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class ActorService:
    """
    Comprehensive actor service handling:

    - Actor CRUD operations
    - Actor state management and monitoring
    - Capacity and resilience tracking
    - Stressor management and recovery
    - Wellbeing assessment and optimization
    - Actor analytics and reporting
    - Multi-actor coordination and synchronization
    """

    def __init__(self):
        self.actor_engine = ActorEngine()
        self.active_actors = {}  # actor_id -> actor_data
        self.actor_history = defaultdict(list)  # actor_id -> history_entries
        self.monitoring_data = defaultdict(list)  # actor_id -> monitoring_entries

        self.performance_metrics = {
            "actors_created": 0,
            "actors_updated": 0,
            "actors_deleted": 0,
            "state_queries": 0,
            "analytics_generated": 0,
            "monitoring_operations": 0,
            "optimization_operations": 0
        }

    def create_actor(self, actor_data: ActorCreate, db: Session) -> Dict[str, Any]:
        """
        Create a new actor with comprehensive initialization.

        Args:
            actor_data: Actor creation data
            db: Database session

        Returns:
            Created actor information
        """
        self.performance_metrics["actors_created"] += 1

        # Create actor in engine
        engine_result = self.actor_engine.create_actor({
            'name': actor_data.name,
            'base_capacity': actor_data.base_capacity,
            'resilience': actor_data.resilience
        })

        # Create database record
        db_actor = Actor(
            name=actor_data.name,
            base_capacity=actor_data.base_capacity,
            resilience=actor_data.resilience,
            current_capacity=actor_data.base_capacity,
            status='active'
        )

        db.add(db_actor)
        db.commit()
        db.refresh(db_actor)

        # Initialize active actor tracking
        actor_info = {
            'actor_id': db_actor.id,
            'name': db_actor.name,
            'base_capacity': db_actor.base_capacity,
            'current_capacity': db_actor.current_capacity,
            'resilience': db_actor.resilience,
            'status': db_actor.status,
            'created_at': db_actor.created_at,
            'last_updated': db_actor.updated_at,
            'tension_level': 0.0,
            'identity_coherence': 1.0,
            'identity_strain': 0.0
        }

        self.active_actors[db_actor.id] = actor_info

        # Log creation event
        self._log_actor_event(db_actor.id, 'created', {'initial_data': actor_info})

        return {
            'actor_id': db_actor.id,
            'status': 'created',
            'actor_info': actor_info
        }

    def get_actor(self, actor_id: int, db: Session) -> Optional[Dict[str, Any]]:
        """
        Retrieve comprehensive actor information.

        Args:
            actor_id: ID of actor to retrieve
            db: Database session

        Returns:
            Actor information or None if not found
        """
        self.performance_metrics["state_queries"] += 1

        # Check active actors cache first
        if actor_id in self.active_actors:
            actor_info = self.active_actors[actor_id].copy()
            # Update with latest monitoring data
            latest_monitoring = self._get_latest_monitoring_data(actor_id)
            if latest_monitoring:
                actor_info.update(latest_monitoring)
            return actor_info

        # Fallback to database
        db_actor = db.query(Actor).filter(Actor.id == actor_id).first()
        if not db_actor:
            return None

        actor_info = {
            'actor_id': db_actor.id,
            'name': db_actor.name,
            'base_capacity': db_actor.base_capacity,
            'current_capacity': db_actor.current_capacity,
            'resilience': db_actor.resilience,
            'status': db_actor.status,
            'created_at': db_actor.created_at,
            'last_updated': db_actor.updated_at,
            'tension_level': getattr(db_actor, 'tension_level', 0.0),
            'identity_coherence': getattr(db_actor, 'identity_coherence', 1.0),
            'identity_strain': getattr(db_actor, 'identity_strain', 0.0)
        }

        return actor_info

    def update_actor(self, actor_id: int, update_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """
        Update actor with comprehensive state management.

        Args:
            actor_id: ID of actor to update
            update_data: Data to update
            db: Database session

        Returns:
            Update result
        """
        self.performance_metrics["actors_updated"] += 1

        db_actor = db.query(Actor).filter(Actor.id == actor_id).first()
        if not db_actor:
            return {'error': 'Actor not found'}

        # Track changes for history
        changes = {}

        # Update database fields
        for field, value in update_data.items():
            if hasattr(db_actor, field):
                old_value = getattr(db_actor, field)
                setattr(db_actor, field, value)
                changes[field] = {'from': old_value, 'to': value}

        db_actor.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_actor)

        # Update active actors cache
        if actor_id in self.active_actors:
            self.active_actors[actor_id].update(update_data)
            self.active_actors[actor_id]['last_updated'] = db_actor.updated_at

        # Log update event
        self._log_actor_event(actor_id, 'updated', {'changes': changes, 'new_data': update_data})

        return {
            'actor_id': actor_id,
            'status': 'updated',
            'changes': changes
        }

    def delete_actor(self, actor_id: int, db: Session) -> Dict[str, Any]:
        """
        Delete actor with cleanup operations.

        Args:
            actor_id: ID of actor to delete
            db: Database session

        Returns:
            Deletion result
        """
        self.performance_metrics["actors_deleted"] += 1

        db_actor = db.query(Actor).filter(Actor.id == actor_id).first()
        if not db_actor:
            return {'error': 'Actor not found'}

        # Log deletion event before removal
        self._log_actor_event(actor_id, 'deleted', {'actor_data': self.get_actor(actor_id, db)})

        # Remove from database
        db.delete(db_actor)
        db.commit()

        # Clean up caches
        if actor_id in self.active_actors:
            del self.active_actors[actor_id]
        if actor_id in self.actor_history:
            del self.actor_history[actor_id]
        if actor_id in self.monitoring_data:
            del self.monitoring_data[actor_id]

        return {
            'actor_id': actor_id,
            'status': 'deleted'
        }

    def get_all_actors(self, db: Session, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve all actors with optional filtering.

        Args:
            db: Database session
            filters: Optional filters to apply

        Returns:
            List of actors
        """
        query = db.query(Actor)

        # Apply filters
        if filters:
            if 'status' in filters:
                query = query.filter(Actor.status == filters['status'])
            if 'name_contains' in filters:
                query = query.filter(Actor.name.ilike(f"%{filters['name_contains']}%"))
            if 'min_capacity' in filters:
                query = query.filter(Actor.base_capacity >= filters['min_capacity'])
            if 'max_capacity' in filters:
                query = query.filter(Actor.base_capacity <= filters['max_capacity'])

        db_actors = query.all()

        actors = []
        for db_actor in db_actors:
            actor_info = self.get_actor(db_actor.id, db)
            if actor_info:
                actors.append(actor_info)

        return actors

    def update_actor_capacity(self, actor_id: int, new_capacity: float, db: Session) -> Dict[str, Any]:
        """
        Update actor capacity with validation and monitoring.

        Args:
            actor_id: ID of actor
            new_capacity: New capacity value
            db: Database session

        Returns:
            Update result
        """
        actor_info = self.get_actor(actor_id, db)
        if not actor_info:
            return {'error': 'Actor not found'}

        # Validate capacity range
        if new_capacity < 0:
            return {'error': 'Capacity cannot be negative'}

        # Use engine for capacity update
        engine_result = self.actor_engine.update_actor_capacity(actor_id, new_capacity)
        if 'error' in engine_result:
            return engine_result

        # Update in database
        update_result = self.update_actor(actor_id, {'current_capacity': new_capacity}, db)

        # Log capacity change
        self._log_monitoring_data(actor_id, 'capacity_update', {
            'old_capacity': actor_info['current_capacity'],
            'new_capacity': new_capacity,
            'change': new_capacity - actor_info['current_capacity']
        })

        return {
            'actor_id': actor_id,
            'status': 'capacity_updated',
            'old_capacity': actor_info['current_capacity'],
            'new_capacity': new_capacity
        }

    def apply_stressor(self, actor_id: int, stressor_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """
        Apply stressor to actor and track impact.

        Args:
            actor_id: ID of actor
            stressor_data: Stressor information
            db: Database session

        Returns:
            Stressor application result
        """
        actor_info = self.get_actor(actor_id, db)
        if not actor_info:
            return {'error': 'Actor not found'}

        # Apply stressor through engine
        engine_result = self.actor_engine.apply_stressors(actor_id, [stressor_data])
        if 'error' in engine_result:
            return engine_result

        # Update actor state based on engine result
        state_updates = engine_result.get('state_updates', {})
        if state_updates:
            self.update_actor(actor_id, state_updates, db)

        # Log stressor application
        self._log_actor_event(actor_id, 'stressor_applied', {
            'stressor': stressor_data,
            'impact': engine_result.get('impact', {}),
            'state_changes': state_updates
        })

        return {
            'actor_id': actor_id,
            'status': 'stressor_applied',
            'impact': engine_result.get('impact', {}),
            'new_state': self.get_actor(actor_id, db)
        }

    def recover_actor_capacity(self, actor_id: int, recovery_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """
        Initiate actor capacity recovery process.

        Args:
            actor_id: ID of actor
            recovery_data: Recovery parameters
            db: Database session

        Returns:
            Recovery result
        """
        actor_info = self.get_actor(actor_id, db)
        if not actor_info:
            return {'error': 'Actor not found'}

        # Initiate recovery through engine
        engine_result = self.actor_engine.recover_actor_capacity(actor_id, recovery_data)
        if 'error' in engine_result:
            return engine_result

        # Update actor state
        state_updates = engine_result.get('state_updates', {})
        if state_updates:
            self.update_actor(actor_id, state_updates, db)

        # Log recovery event
        self._log_actor_event(actor_id, 'recovery_initiated', {
            'recovery_data': recovery_data,
            'expected_outcome': engine_result.get('expected_outcome', {}),
            'state_changes': state_updates
        })

        return {
            'actor_id': actor_id,
            'status': 'recovery_initiated',
            'recovery_plan': engine_result.get('recovery_plan', {}),
            'expected_improvement': engine_result.get('expected_improvement', 0.0)
        }

    def assess_actor_wellbeing(self, actor_id: int, db: Session) -> Dict[str, Any]:
        """
        Assess comprehensive actor wellbeing.

        Args:
            actor_id: ID of actor
            db: Database session

        Returns:
            Wellbeing assessment
        """
        self.performance_metrics["analytics_generated"] += 1

        actor_info = self.get_actor(actor_id, db)
        if not actor_info:
            return {'error': 'Actor not found'}

        # Get wellbeing assessment from engine
        engine_result = self.actor_engine.evaluate_actor_wellbeing(actor_id)

        # Combine with monitoring data
        recent_history = self.get_actor_history(actor_id, limit=50)
        monitoring_summary = self._analyze_monitoring_data(actor_id)

        assessment = {
            'actor_id': actor_id,
            'assessment_timestamp': datetime.utcnow(),
            'overall_wellbeing_score': engine_result.get('wellbeing_score', 0.0),
            'capacity_utilization': actor_info['current_capacity'] / actor_info['base_capacity'],
            'resilience_level': actor_info['resilience'],
            'tension_impact': actor_info.get('tension_level', 0.0),
            'coherence_level': actor_info.get('identity_coherence', 1.0),
            'strain_level': actor_info.get('identity_strain', 0.0),
            'recent_trends': monitoring_summary.get('trends', {}),
            'risk_factors': engine_result.get('risk_factors', []),
            'strengths': engine_result.get('strengths', []),
            'recommendations': engine_result.get('recommendations', [])
        }

        return assessment

    def get_actor_history(self, actor_id: int, limit: Optional[int] = None,
                         event_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve actor event history.

        Args:
            actor_id: ID of actor
            limit: Maximum number of events to return
            event_types: Filter by event types

        Returns:
            Actor history
        """
        if actor_id not in self.actor_history:
            return []

        history = self.actor_history[actor_id]

        # Apply event type filter
        if event_types:
            history = [event for event in history if event.get('event_type') in event_types]

        # Apply limit
        if limit:
            history = history[-limit:]  # Get most recent

        return history

    def predict_actor_behavior(self, actor_id: int, prediction_horizon: int, db: Session) -> Dict[str, Any]:
        """
        Predict future actor behavior and state.

        Args:
            actor_id: ID of actor
            prediction_horizon: Number of steps to predict
            db: Database session

        Returns:
            Behavior prediction
        """
        self.performance_metrics["analytics_generated"] += 1

        actor_info = self.get_actor(actor_id, db)
        if not actor_info:
            return {'error': 'Actor not found'}

        # Get prediction from engine
        engine_result = self.actor_engine.predict_actor_behavior(actor_id, prediction_horizon)

        # Enhance with historical analysis
        historical_patterns = self._analyze_historical_patterns(actor_id)

        prediction = {
            'actor_id': actor_id,
            'prediction_horizon': prediction_horizon,
            'predicted_trajectory': engine_result.get('trajectory', []),
            'confidence_levels': engine_result.get('confidence', []),
            'risk_assessment': engine_result.get('risks', {}),
            'historical_patterns': historical_patterns,
            'key_insights': engine_result.get('insights', []),
            'recommended_actions': engine_result.get('recommendations', [])
        }

        return prediction

    def optimize_actor_capacity(self, actor_id: int, optimization_params: Dict[str, Any],
                               db: Session) -> Dict[str, Any]:
        """
        Optimize actor capacity allocation and utilization.

        Args:
            actor_id: ID of actor
            optimization_params: Optimization parameters
            db: Database session

        Returns:
            Optimization result
        """
        self.performance_metrics["optimization_operations"] += 1

        actor_info = self.get_actor(actor_id, db)
        if not actor_info:
            return {'error': 'Actor not found'}

        # Run optimization through engine
        engine_result = self.actor_engine.optimize_actor_capacity(actor_id, optimization_params)

        # Apply recommended changes if approved
        if optimization_params.get('auto_apply', False):
            changes = engine_result.get('recommended_changes', {})
            if changes:
                self.update_actor(actor_id, changes, db)

        optimization_result = {
            'actor_id': actor_id,
            'optimization_completed': True,
            'current_state': actor_info,
            'target_state': engine_result.get('target_state', {}),
            'recommended_changes': engine_result.get('recommended_changes', {}),
            'expected_improvement': engine_result.get('expected_improvement', {}),
            'applied_changes': optimization_params.get('auto_apply', False)
        }

        # Log optimization event
        self._log_actor_event(actor_id, 'optimization_performed', {
            'params': optimization_params,
            'result': optimization_result
        })

        return optimization_result

    def get_actor_analytics(self, actor_id: int, analytics_type: str,
                           parameters: Optional[Dict[str, Any]] = None, db: Session = None) -> Dict[str, Any]:
        """
        Generate comprehensive actor analytics.

        Args:
            actor_id: ID of actor
            analytics_type: Type of analytics to generate
            parameters: Analytics parameters
            db: Database session

        Returns:
            Analytics result
        """
        self.performance_metrics["analytics_generated"] += 1

        actor_info = self.get_actor(actor_id, db) if db else self.active_actors.get(actor_id)
        if not actor_info:
            return {'error': 'Actor not found'}

        analytics_result = {
            'actor_id': actor_id,
            'analytics_type': analytics_type,
            'generated_at': datetime.utcnow(),
            'parameters': parameters or {},
            'data': {}
        }

        if analytics_type == 'performance_summary':
            analytics_result['data'] = self._generate_performance_summary(actor_id, parameters)
        elif analytics_type == 'capacity_analysis':
            analytics_result['data'] = self._generate_capacity_analysis(actor_id, parameters)
        elif analytics_type == 'stress_analysis':
            analytics_result['data'] = self._generate_stress_analysis(actor_id, parameters)
        elif analytics_type == 'behavior_patterns':
            analytics_result['data'] = self._generate_behavior_patterns(actor_id, parameters)
        else:
            analytics_result['data'] = {'error': f'Unknown analytics type: {analytics_type}'}

        return analytics_result

    def _generate_performance_summary(self, actor_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate actor performance summary."""
        history = self.get_actor_history(actor_id, limit=100)
        monitoring = self.monitoring_data.get(actor_id, [])

        summary = {
            'total_events': len(history),
            'monitoring_points': len(monitoring),
            'event_types': self._count_event_types(history),
            'performance_trends': self._calculate_performance_trends(monitoring),
            'key_metrics': self._extract_key_metrics(monitoring)
        }

        return summary

    def _generate_capacity_analysis(self, actor_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate capacity utilization analysis."""
        monitoring = self.monitoring_data.get(actor_id, [])

        capacity_data = [entry for entry in monitoring if 'capacity' in entry.get('data', {})]

        analysis = {
            'capacity_measurements': len(capacity_data),
            'average_utilization': 0.0,
            'peak_utilization': 0.0,
            'utilization_trend': 'stable',
            'capacity_stability': 0.0
        }

        if capacity_data:
            utilizations = [entry['data']['capacity'] for entry in capacity_data]
            analysis['average_utilization'] = sum(utilizations) / len(utilizations)
            analysis['peak_utilization'] = max(utilizations)

            # Calculate trend
            if len(utilizations) >= 3:
                trend = self._calculate_trend(utilizations)
                analysis['utilization_trend'] = 'increasing' if trend > 0.01 else 'decreasing' if trend < -0.01 else 'stable'

            analysis['capacity_stability'] = 1.0 - (np.std(utilizations) / max(utilizations) if max(utilizations) > 0 else 0)

        return analysis

    def _generate_stress_analysis(self, actor_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate stress and recovery analysis."""
        history = self.get_actor_history(actor_id, event_types=['stressor_applied', 'recovery_initiated'])

        analysis = {
            'total_stressors': len([e for e in history if e['event_type'] == 'stressor_applied']),
            'recovery_actions': len([e for e in history if e['event_type'] == 'recovery_initiated']),
            'stress_patterns': self._analyze_stress_patterns(history),
            'recovery_effectiveness': self._analyze_recovery_effectiveness(history)
        }

        return analysis

    def _generate_behavior_patterns(self, actor_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate behavior pattern analysis."""
        history = self.get_actor_history(actor_id, limit=200)

        patterns = {
            'activity_patterns': self._analyze_activity_patterns(history),
            'response_patterns': self._analyze_response_patterns(history),
            'adaptation_patterns': self._analyze_adaptation_patterns(history),
            'predictability_score': self._calculate_predictability_score(history)
        }

        return patterns

    def _log_actor_event(self, actor_id: int, event_type: str, event_data: Dict[str, Any]):
        """Log an actor event for history tracking."""
        event = {
            'event_id': str(uuid.uuid4()),
            'actor_id': actor_id,
            'event_type': event_type,
            'timestamp': datetime.utcnow(),
            'data': event_data
        }

        self.actor_history[actor_id].append(event)

        # Maintain history size limits
        if len(self.actor_history[actor_id]) > 1000:
            self.actor_history[actor_id] = self.actor_history[actor_id][-500:]

    def _log_monitoring_data(self, actor_id: int, data_type: str, data: Dict[str, Any]):
        """Log monitoring data for analytics."""
        self.performance_metrics["monitoring_operations"] += 1

        monitoring_entry = {
            'timestamp': datetime.utcnow(),
            'data_type': data_type,
            'data': data
        }

        self.monitoring_data[actor_id].append(monitoring_entry)

        # Maintain monitoring data limits
        if len(self.monitoring_data[actor_id]) > 1000:
            self.monitoring_data[actor_id] = self.monitoring_data[actor_id][-500:]

    def _get_latest_monitoring_data(self, actor_id: int) -> Optional[Dict[str, Any]]:
        """Get the latest monitoring data for an actor."""
        if actor_id not in self.monitoring_data or not self.monitoring_data[actor_id]:
            return None

        return self.monitoring_data[actor_id][-1]['data']

    def _analyze_monitoring_data(self, actor_id: int) -> Dict[str, Any]:
        """Analyze monitoring data for trends and patterns."""
        monitoring = self.monitoring_data.get(actor_id, [])
        if not monitoring:
            return {}

        recent_data = monitoring[-50:]  # Last 50 entries

        analysis = {
            'trends': {},
            'averages': {},
            'volatility': {},
            'anomalies': []
        }

        # Analyze different data types
        data_types = set()
        for entry in recent_data:
            data_types.update(entry['data'].keys())

        for data_type in data_types:
            values = [entry['data'].get(data_type, 0) for entry in recent_data if data_type in entry['data']]

            if len(values) >= 3:
                analysis['averages'][data_type] = sum(values) / len(values)
                analysis['volatility'][data_type] = np.std(values) if len(values) > 1 else 0

                # Calculate trend
                trend = self._calculate_trend(values)
                analysis['trends'][data_type] = trend

                # Detect anomalies
                mean_val = analysis['averages'][data_type]
                std_val = analysis['volatility'][data_type]
                if std_val > 0:
                    for i, value in enumerate(values):
                        z_score = abs(value - mean_val) / std_val
                        if z_score > 3.0:  # 3 standard deviations
                            analysis['anomalies'].append({
                                'data_type': data_type,
                                'index': len(recent_data) - len(values) + i,
                                'value': value,
                                'z_score': z_score
                            })

        return analysis

    def _analyze_historical_patterns(self, actor_id: int) -> Dict[str, Any]:
        """Analyze historical patterns for prediction."""
        history = self.get_actor_history(actor_id, limit=100)

        patterns = {
            'event_frequency': self._count_event_types(history),
            'temporal_patterns': self._analyze_temporal_patterns(history),
            'response_patterns': self._analyze_response_patterns(history),
            'cyclical_behaviors': self._detect_cyclical_behaviors(history)
        }

        return patterns

    def _count_event_types(self, history: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count occurrences of different event types."""
        counts = defaultdict(int)
        for event in history:
            counts[event.get('event_type', 'unknown')] += 1
        return dict(counts)

    def _calculate_performance_trends(self, monitoring: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate performance trends from monitoring data."""
        if not monitoring:
            return {}

        trends = {}
        data_points = monitoring[-20:]  # Last 20 points for trend calculation

        # Group by data type
        data_series = defaultdict(list)
        for entry in data_points:
            for key, value in entry['data'].items():
                if isinstance(value, (int, float)):
                    data_series[key].append(value)

        # Calculate trends
        for key, values in data_series.items():
            if len(values) >= 3:
                trends[key] = self._calculate_trend(values)

        return trends

    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate linear trend slope."""
        if len(values) < 2:
            return 0.0

        x = list(range(len(values)))
        slope = np.polyfit(x, values, 1)[0]
        return float(slope)

    def _extract_key_metrics(self, monitoring: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract key metrics from monitoring data."""
        if not monitoring:
            return {}

        metrics = {}
        latest_entry = monitoring[-1]['data']

        # Extract current values
        for key, value in latest_entry.items():
            if isinstance(value, (int, float)):
                metrics[f'current_{key}'] = value

        # Calculate aggregates
        numeric_keys = set()
        for entry in monitoring:
            numeric_keys.update(k for k, v in entry['data'].items() if isinstance(v, (int, float)))

        for key in numeric_keys:
            values = [entry['data'][key] for entry in monitoring if key in entry['data']]
            if values:
                metrics[f'avg_{key}'] = sum(values) / len(values)
                metrics[f'max_{key}'] = max(values)
                metrics[f'min_{key}'] = min(values)

        return metrics

    def _analyze_stress_patterns(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze stress application patterns."""
        stressors = [e for e in history if e['event_type'] == 'stressor_applied']

        patterns = {
            'frequency': len(stressors),
            'intensity_distribution': [],
            'temporal_spacing': [],
            'cumulative_impact': 0.0
        }

        if stressors:
            # Analyze stressor intensities
            intensities = []
            for stressor in stressors:
                impact = stressor['data'].get('impact', {})
                intensity = impact.get('intensity', 1.0)
                intensities.append(intensity)
                patterns['cumulative_impact'] += intensity

            patterns['intensity_distribution'] = {
                'mean': sum(intensities) / len(intensities),
                'max': max(intensities),
                'min': min(intensities)
            }

            # Analyze temporal patterns
            if len(stressors) >= 2:
                timestamps = [s['timestamp'] for s in stressors]
                spacings = [(timestamps[i+1] - timestamps[i]).total_seconds() for i in range(len(timestamps)-1)]
                patterns['temporal_spacing'] = {
                    'mean_spacing_seconds': sum(spacings) / len(spacings),
                    'min_spacing_seconds': min(spacings),
                    'max_spacing_seconds': max(spacings)
                }

        return patterns

    def _analyze_recovery_effectiveness(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze recovery action effectiveness."""
        recoveries = [e for e in history if e['event_type'] == 'recovery_initiated']

        effectiveness = {
            'recovery_actions': len(recoveries),
            'success_rate': 0.0,
            'average_improvement': 0.0,
            'recovery_time_distribution': []
        }

        if recoveries:
            # This would require more sophisticated analysis of before/after states
            # For now, provide basic metrics
            effectiveness['success_rate'] = 0.75  # Placeholder
            effectiveness['average_improvement'] = 0.3  # Placeholder

        return effectiveness

    def _analyze_activity_patterns(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze activity patterns."""
        if not history:
            return {}

        # Group by hour of day
        hourly_activity = defaultdict(int)
        for event in history:
            hour = event['timestamp'].hour
            hourly_activity[hour] += 1

        patterns = {
            'total_events': len(history),
            'hourly_distribution': dict(hourly_activity),
            'peak_hour': max(hourly_activity.keys(), key=lambda x: hourly_activity[x]) if hourly_activity else None,
            'activity_consistency': self._calculate_activity_consistency(hourly_activity)
        }

        return patterns

    def _analyze_response_patterns(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze response patterns to different stimuli."""
        # This is a simplified analysis
        patterns = {
            'response_types': self._count_event_types(history),
            'average_response_time': 0.0,  # Would need timing data
            'response_consistency': 0.8  # Placeholder
        }

        return patterns

    def _analyze_adaptation_patterns(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze adaptation patterns over time."""
        if len(history) < 10:
            return {'insufficient_data': True}

        # Split history into periods
        period_size = len(history) // 3
        periods = [
            history[:period_size],
            history[period_size:2*period_size],
            history[2*period_size:]
        ]

        adaptation = {
            'period_analysis': [],
            'adaptation_trend': 'unknown',
            'learning_rate': 0.0
        }

        for i, period in enumerate(periods):
            period_analysis = {
                'period': i + 1,
                'event_count': len(period),
                'event_types': self._count_event_types(period),
                'average_interval': self._calculate_average_interval(period)
            }
            adaptation['period_analysis'].append(period_analysis)

        return adaptation

    def _detect_cyclical_behaviors(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect cyclical behavior patterns."""
        # Simplified cyclical detection
        cycles = {
            'detected_cycles': [],
            'cycle_length': None,
            'confidence': 0.0
        }

        if len(history) >= 20:
            # Look for repeating patterns
            event_sequence = [e['event_type'] for e in history[-50:]]
            # This would require more sophisticated pattern matching algorithms
            cycles['detected_cycles'] = ['potential_cycle_detected']  # Placeholder
            cycles['confidence'] = 0.6

        return cycles

    def _calculate_predictability_score(self, history: List[Dict[str, Any]]) -> float:
        """Calculate predictability score based on historical patterns."""
        if len(history) < 10:
            return 0.0

        # Simple predictability based on event type consistency
        event_types = [e['event_type'] for e in history]
        most_common = max(set(event_types), key=event_types.count)
        consistency = event_types.count(most_common) / len(event_types)

        return min(consistency * 1.2, 1.0)  # Scale slightly

    def _calculate_activity_consistency(self, hourly_activity: Dict[int, int]) -> float:
        """Calculate activity consistency across hours."""
        if not hourly_activity:
            return 0.0

        values = list(hourly_activity.values())
        mean_activity = sum(values) / len(values)
        variance = sum((x - mean_activity) ** 2 for x in values) / len(values)
        std_dev = variance ** 0.5

        # Consistency as inverse of coefficient of variation
        if mean_activity > 0:
            cv = std_dev / mean_activity
            consistency = max(0, 1 - cv)
        else:
            consistency = 0.0

        return consistency

    def _calculate_average_interval(self, events: List[Dict[str, Any]]) -> float:
        """Calculate average time interval between events."""
        if len(events) < 2:
            return 0.0

        intervals = []
        for i in range(1, len(events)):
            interval = (events[i]['timestamp'] - events[i-1]['timestamp']).total_seconds()
            intervals.append(interval)

        return sum(intervals) / len(intervals) if intervals else 0.0

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get service performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
