"""
TensionField Context Service

Advanced context management service providing comprehensive context lifecycle
management, pressure application, activation control, and environmental analysis.

Target: Complete context management with dynamic pressure modeling.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import logging
from datetime import datetime
from collections import defaultdict
import uuid

from ..context.context_engine import ContextEngine
from ..context.pressure_engine import PressureEngine
from ..db import Context
from ..schemas import ContextCreate, Context as ContextSchema
from ..db import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class ContextService:
    """
    Comprehensive context service handling:

    - Context CRUD operations and lifecycle management
    - Dynamic activation and deactivation
    - Pressure application and modulation
    - Context interaction and cascading effects
    - Environmental analysis and prediction
    - Context optimization and adaptation
    """

    def __init__(self):
        self.context_engine = ContextEngine()
        self.pressure_engine = PressureEngine()
        self.active_contexts = {}  # context_id -> context_data
        self.context_history = defaultdict(list)  # context_id -> history_entries
        self.context_monitoring = defaultdict(list)  # context_id -> monitoring_entries
        self.context_interactions = defaultdict(list)  # context_id -> interaction_log

        self.performance_metrics = {
            "contexts_created": 0,
            "contexts_activated": 0,
            "contexts_deactivated": 0,
            "pressure_calculations": 0,
            "interaction_analyses": 0,
            "environmental_assessments": 0,
            "optimizations_performed": 0,
            "predictions_generated": 0,
            "analytics_runs": 0
        }

    def create_context(self, context_data: ContextCreate, db: Session) -> Dict[str, Any]:
        """
        Create a new context with comprehensive initialization.

        Args:
            context_data: Context creation data
            db: Database session

        Returns:
            Created context information
        """
        self.performance_metrics["contexts_created"] += 1

        # Create context in engine
        engine_result = self.context_engine.create_context({
            'name': context_data.name,
            'description': context_data.description,
            'context_type': context_data.context_type,
            'base_pressure': context_data.base_pressure,
            'activation_threshold': context_data.activation_threshold,
            'decay_rate': context_data.decay_rate
        })

        # Create database record
        db_context = Context(
            name=context_data.name,
            description=context_data.description,
            context_type=context_data.context_type,
            base_pressure=context_data.base_pressure,
            activation_threshold=context_data.activation_threshold,
            decay_rate=context_data.decay_rate,
            status='inactive'
        )

        db.add(db_context)
        db.commit()
        db.refresh(db_context)

        # Initialize active context tracking
        context_info = {
            'context_id': db_context.id,
            'name': db_context.name,
            'description': db_context.description,
            'context_type': db_context.context_type,
            'base_pressure': db_context.base_pressure,
            'activation_threshold': db_context.activation_threshold,
            'decay_rate': db_context.decay_rate,
            'status': db_context.status,
            'created_at': db_context.created_at,
            'last_updated': db_context.updated_at,
            'current_pressure': 0.0,
            'activation_level': 0.0,
            'active_since': None,
            'pressure_history': [],
            'influence_radius': 0.0
        }

        self.active_contexts[db_context.id] = context_info

        # Log creation event
        self._log_context_event(db_context.id, 'created', {'initial_data': context_info})

        return {
            'context_id': db_context.id,
            'status': 'created',
            'context_info': context_info
        }

    def get_context(self, context_id: int, db: Session) -> Optional[Dict[str, Any]]:
        """
        Retrieve comprehensive context information.

        Args:
            context_id: ID of context to retrieve
            db: Database session

        Returns:
            Context information or None if not found
        """
        # Check active contexts cache first
        if context_id in self.active_contexts:
            context_info = self.active_contexts[context_id].copy()
            # Update with latest monitoring data
            latest_monitoring = self._get_latest_monitoring_data(context_id)
            if latest_monitoring:
                context_info.update(latest_monitoring)
            return context_info

        # Fallback to database
        db_context = db.query(Context).filter(Context.id == context_id).first()
        if not db_context:
            return None

        context_info = {
            'context_id': db_context.id,
            'name': db_context.name,
            'description': db_context.description,
            'context_type': db_context.context_type,
            'base_pressure': db_context.base_pressure,
            'activation_threshold': db_context.activation_threshold,
            'decay_rate': db_context.decay_rate,
            'status': db_context.status,
            'created_at': db_context.created_at,
            'last_updated': db_context.updated_at,
            'current_pressure': getattr(db_context, 'current_pressure', 0.0),
            'activation_level': getattr(db_context, 'activation_level', 0.0),
            'active_since': getattr(db_context, 'active_since', None),
            'influence_radius': getattr(db_context, 'influence_radius', 0.0)
        }

        return context_info

    def update_context(self, context_id: int, update_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """
        Update context with comprehensive state management.

        Args:
            context_id: ID of context to update
            update_data: Data to update
            db: Database session

        Returns:
            Update result
        """
        db_context = db.query(Context).filter(Context.id == context_id).first()
        if not db_context:
            return {'error': 'Context not found'}

        # Track changes for history
        changes = {}

        # Update database fields
        for field, value in update_data.items():
            if hasattr(db_context, field):
                old_value = getattr(db_context, field)
                setattr(db_context, field, value)
                changes[field] = {'from': old_value, 'to': value}

        db_context.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_context)

        # Update active contexts cache
        if context_id in self.active_contexts:
            self.active_contexts[context_id].update(update_data)
            self.active_contexts[context_id]['last_updated'] = db_context.updated_at

        # Log update event
        self._log_context_event(context_id, 'updated', {'changes': changes, 'new_data': update_data})

        return {
            'context_id': context_id,
            'status': 'updated',
            'changes': changes
        }

    def delete_context(self, context_id: int, db: Session) -> Dict[str, Any]:
        """
        Delete context with cleanup operations.

        Args:
            context_id: ID of context to delete
            db: Database session

        Returns:
            Deletion result
        """
        db_context = db.query(Context).filter(Context.id == context_id).first()
        if not db_context:
            return {'error': 'Context not found'}

        # Check if context is currently active
        if db_context.status == 'active':
            self.deactivate_context(context_id, db)

        # Log deletion event before removal
        self._log_context_event(context_id, 'deleted', {'context_data': self.get_context(context_id, db)})

        # Remove from database
        db.delete(db_context)
        db.commit()

        # Clean up caches
        if context_id in self.active_contexts:
            del self.active_contexts[context_id]
        if context_id in self.context_history:
            del self.context_history[context_id]
        if context_id in self.context_monitoring:
            del self.context_monitoring[context_id]
        if context_id in self.context_interactions:
            del self.context_interactions[context_id]

        return {
            'context_id': context_id,
            'status': 'deleted'
        }

    def activate_context(self, context_id: int, activation_params: Optional[Dict[str, Any]] = None,
                        db: Session = None) -> Dict[str, Any]:
        """
        Activate a context with pressure application.

        Args:
            context_id: ID of context to activate
            activation_params: Activation parameters
            db: Database session

        Returns:
            Activation result
        """
        self.performance_metrics["contexts_activated"] += 1

        context_info = self.get_context(context_id, db) if db else self.active_contexts.get(context_id)
        if not context_info:
            return {'error': 'Context not found'}

        if context_info['status'] == 'active':
            return {'error': 'Context already active'}

        # Use engine for activation
        activation_params = activation_params or {}
        engine_result = self.context_engine.activate_context(context_id, activation_params)
        if 'error' in engine_result:
            return engine_result

        # Update context state
        state_updates = {
            'status': 'active',
            'activation_level': 1.0,
            'active_since': datetime.utcnow(),
            'current_pressure': context_info['base_pressure']
        }

        if db:
            update_result = self.update_context(context_id, state_updates, db)
        else:
            self.active_contexts[context_id].update(state_updates)

        # Calculate and apply pressure effects
        pressure_result = self.apply_context_pressure(context_id, db)

        # Log activation event
        self._log_context_event(context_id, 'activated', {
            'activation_params': activation_params,
            'pressure_effects': pressure_result,
            'state_changes': state_updates
        })

        return {
            'context_id': context_id,
            'status': 'activated',
            'activation_level': 1.0,
            'pressure_applied': pressure_result.get('pressure_applied', 0.0),
            'affected_entities': pressure_result.get('affected_entities', 0)
        }

    def deactivate_context(self, context_id: int, deactivation_params: Optional[Dict[str, Any]] = None,
                          db: Session = None) -> Dict[str, Any]:
        """
        Deactivate a context and remove pressure effects.

        Args:
            context_id: ID of context to deactivate
            deactivation_params: Deactivation parameters
            db: Database session

        Returns:
            Deactivation result
        """
        self.performance_metrics["contexts_deactivated"] += 1

        context_info = self.get_context(context_id, db) if db else self.active_contexts.get(context_id)
        if not context_info:
            return {'error': 'Context not found'}

        if context_info['status'] != 'active':
            return {'error': 'Context not active'}

        # Use engine for deactivation
        deactivation_params = deactivation_params or {}
        engine_result = self.context_engine.deactivate_context(context_id, deactivation_params)

        # Update context state
        active_duration = None
        if context_info.get('active_since'):
            active_duration = (datetime.utcnow() - context_info['active_since']).total_seconds()

        state_updates = {
            'status': 'inactive',
            'activation_level': 0.0,
            'current_pressure': 0.0,
            'active_since': None
        }

        if db:
            update_result = self.update_context(context_id, state_updates, db)
        else:
            self.active_contexts[context_id].update(state_updates)

        # Remove pressure effects
        pressure_removal = self.remove_context_pressure(context_id, db)

        # Log deactivation event
        self._log_context_event(context_id, 'deactivated', {
            'deactivation_params': deactivation_params,
            'active_duration': active_duration,
            'pressure_removed': pressure_removal,
            'state_changes': state_updates
        })

        return {
            'context_id': context_id,
            'status': 'deactivated',
            'active_duration': active_duration,
            'pressure_removed': pressure_removal.get('pressure_removed', 0.0),
            'affected_entities': pressure_removal.get('affected_entities', 0)
        }

    def apply_context_pressure(self, context_id: int, db: Session = None) -> Dict[str, Any]:
        """
        Apply context pressure to affected roles and obligations.

        Args:
            context_id: ID of context
            db: Database session

        Returns:
            Pressure application result
        """
        self.performance_metrics["pressure_calculations"] += 1

        context_info = self.get_context(context_id, db) if db else self.active_contexts.get(context_id)
        if not context_info:
            return {'error': 'Context not found'}

        # Calculate pressure effects
        pressure_result = self.pressure_engine.calculate_context_pressure(context_id, context_info)

        # Apply pressure to roles
        role_pressure_result = self.pressure_engine.apply_role_pressure_boost(
            context_id, pressure_result.get('role_effects', {})
        )

        # Apply pressure to obligations
        obligation_pressure_result = self.pressure_engine.apply_obligation_pressure_modifier(
            context_id, pressure_result.get('obligation_effects', {})
        )

        total_affected = (role_pressure_result.get('affected_roles', 0) +
                         obligation_pressure_result.get('affected_obligations', 0))

        pressure_application = {
            'context_id': context_id,
            'pressure_applied': pressure_result.get('total_pressure', 0.0),
            'affected_entities': total_affected,
            'role_effects': role_pressure_result,
            'obligation_effects': obligation_pressure_result,
            'pressure_distribution': pressure_result.get('pressure_distribution', {})
        }

        # Log pressure application
        self._log_context_monitoring(context_id, 'pressure_applied', pressure_application)

        return pressure_application

    def remove_context_pressure(self, context_id: int, db: Session = None) -> Dict[str, Any]:
        """
        Remove context pressure effects.

        Args:
            context_id: ID of context
            db: Database session

        Returns:
            Pressure removal result
        """
        self.performance_metrics["pressure_calculations"] += 1

        # Calculate pressure removal effects (inverse of application)
        pressure_result = self.pressure_engine.calculate_context_pressure(context_id, {'status': 'inactive'})

        # Remove pressure from roles
        role_pressure_result = self.pressure_engine.apply_role_pressure_boost(
            context_id, {}, remove=True  # Empty effects to remove all
        )

        # Remove pressure from obligations
        obligation_pressure_result = self.pressure_engine.apply_obligation_pressure_modifier(
            context_id, {}, remove=True
        )

        total_affected = (role_pressure_result.get('affected_roles', 0) +
                         obligation_pressure_result.get('affected_obligations', 0))

        pressure_removal = {
            'context_id': context_id,
            'pressure_removed': pressure_result.get('total_pressure', 0.0),
            'affected_entities': total_affected,
            'role_effects_removed': role_pressure_result,
            'obligation_effects_removed': obligation_pressure_result
        }

        # Log pressure removal
        self._log_context_monitoring(context_id, 'pressure_removed', pressure_removal)

        return pressure_removal

    def get_active_contexts(self, db: Session) -> List[Dict[str, Any]]:
        """
        Get all currently active contexts.

        Args:
            db: Database session

        Returns:
            List of active contexts
        """
        active_contexts = []
        for context_info in self.active_contexts.values():
            if context_info.get('status') == 'active':
                active_contexts.append(context_info)

        # Also check database for any missed active contexts
        if db:
            db_active = db.query(Context).filter(Context.status == 'active').all()
            for db_context in db_active:
                if db_context.id not in self.active_contexts:
                    context_info = self.get_context(db_context.id, db)
                    if context_info:
                        active_contexts.append(context_info)

        return active_contexts

    def analyze_context_interactions(self, context_ids: List[int], db: Session = None) -> Dict[str, Any]:
        """
        Analyze interactions between multiple contexts.

        Args:
            context_ids: IDs of contexts to analyze
            db: Database session

        Returns:
            Interaction analysis
        """
        self.performance_metrics["interaction_analyses"] += 1

        contexts_info = []
        for ctx_id in context_ids:
            ctx_info = self.get_context(ctx_id, db) if db else self.active_contexts.get(ctx_id)
            if ctx_info:
                contexts_info.append(ctx_info)

        if not contexts_info:
            return {'error': 'No valid contexts found'}

        # Analyze pressure interactions
        interaction_result = self.pressure_engine.model_pressure_propagation(context_ids)

        # Analyze activation patterns
        activation_patterns = self._analyze_activation_patterns(contexts_info)

        # Calculate interference effects
        interference_effects = self._calculate_interference_effects(contexts_info)

        analysis = {
            'contexts_analyzed': len(contexts_info),
            'interaction_matrix': interaction_result.get('interaction_matrix', {}),
            'pressure_amplification': interaction_result.get('amplification_factor', 1.0),
            'activation_patterns': activation_patterns,
            'interference_effects': interference_effects,
            'recommended_actions': self._generate_interaction_recommendations(interference_effects)
        }

        return analysis

    def predict_context_emergence(self, environmental_factors: Dict[str, Any], db: Session = None) -> Dict[str, Any]:
        """
        Predict potential context emergence based on environmental factors.

        Args:
            environmental_factors: Current environmental conditions
            db: Database session

        Returns:
            Emergence prediction
        """
        self.performance_metrics["predictions_generated"] += 1

        # Use engine for emergence prediction
        engine_result = self.context_engine.predict_context_emergence(environmental_factors)

        # Enhance with historical analysis
        historical_patterns = self._analyze_historical_emergence_patterns(db)

        prediction = {
            'prediction_timestamp': datetime.utcnow(),
            'environmental_factors': environmental_factors,
            'predicted_contexts': engine_result.get('predicted_contexts', []),
            'emergence_probabilities': engine_result.get('probabilities', {}),
            'timeframes': engine_result.get('timeframes', {}),
            'historical_patterns': historical_patterns,
            'confidence_levels': engine_result.get('confidence', {}),
            'preventive_actions': engine_result.get('preventive_actions', [])
        }

        return prediction

    def optimize_context_response(self, context_id: int, optimization_params: Dict[str, Any],
                                db: Session = None) -> Dict[str, Any]:
        """
        Optimize context response and pressure application.

        Args:
            context_id: ID of context
            optimization_params: Optimization parameters
            db: Database session

        Returns:
            Optimization result
        """
        self.performance_metrics["optimizations_performed"] += 1

        context_info = self.get_context(context_id, db) if db else self.active_contexts.get(context_id)
        if not context_info:
            return {'error': 'Context not found'}

        # Run optimization through engines
        context_engine_result = self.context_engine.optimize_context_response(context_id, optimization_params)
        pressure_engine_result = self.pressure_engine.optimize_pressure_response(context_id, optimization_params)

        optimization_result = {
            'context_id': context_id,
            'optimization_applied': True,
            'context_optimizations': context_engine_result.get('optimizations', {}),
            'pressure_optimizations': pressure_engine_result.get('optimizations', {}),
            'expected_improvements': {
                'efficiency_gain': context_engine_result.get('efficiency_gain', 0.0),
                'pressure_reduction': pressure_engine_result.get('pressure_reduction', 0.0)
            },
            'implementation_plan': context_engine_result.get('implementation_plan', [])
        }

        # Apply optimizations if auto-apply is enabled
        if optimization_params.get('auto_apply', False):
            # Apply context optimizations
            context_changes = context_engine_result.get('parameter_changes', {})
            if context_changes and db:
                self.update_context(context_id, context_changes, db)

            optimization_result['changes_applied'] = True
        else:
            optimization_result['changes_applied'] = False

        # Log optimization
        self._log_context_event(context_id, 'optimized', {
            'optimization_params': optimization_params,
            'result': optimization_result
        })

        return optimization_result

    def get_context_analytics(self, context_id: int, analytics_type: str,
                            parameters: Optional[Dict[str, Any]] = None, db: Session = None) -> Dict[str, Any]:
        """
        Generate comprehensive context analytics.

        Args:
            context_id: ID of context
            analytics_type: Type of analytics to generate
            parameters: Analytics parameters
            db: Database session

        Returns:
            Analytics result
        """
        self.performance_metrics["analytics_runs"] += 1

        context_info = self.get_context(context_id, db) if db else self.active_contexts.get(context_id)
        if not context_info:
            return {'error': 'Context not found'}

        analytics_result = {
            'context_id': context_id,
            'analytics_type': analytics_type,
            'generated_at': datetime.utcnow(),
            'parameters': parameters or {},
            'data': {}
        }

        if analytics_type == 'pressure_analysis':
            analytics_result['data'] = self._generate_pressure_analysis(context_id, parameters)
        elif analytics_type == 'activation_analysis':
            analytics_result['data'] = self._generate_activation_analysis(context_id, parameters)
        elif analytics_type == 'interaction_analysis':
            analytics_result['data'] = self._generate_interaction_analysis(context_id, parameters)
        elif analytics_type == 'impact_assessment':
            analytics_result['data'] = self._generate_context_impact_assessment(context_id, parameters)
        else:
            analytics_result['data'] = {'error': f'Unknown analytics type: {analytics_type}'}

        return analytics_result

    def _generate_pressure_analysis(self, context_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate context pressure analysis."""
        monitoring = self.context_monitoring.get(context_id, [])

        pressure_data = [entry for entry in monitoring if 'pressure' in entry.get('data', {})]

        analysis = {
            'pressure_measurements': len(pressure_data),
            'average_pressure': 0.0,
            'peak_pressure': 0.0,
            'pressure_stability': 0.0,
            'pressure_trend': 'stable'
        }

        if pressure_data:
            pressures = [entry['data']['pressure'] for entry in pressure_data]
            analysis['average_pressure'] = sum(pressures) / len(pressures)
            analysis['peak_pressure'] = max(pressures)

            # Calculate trend and stability
            if len(pressures) >= 3:
                trend = self._calculate_trend(pressures)
                analysis['pressure_trend'] = 'increasing' if trend > 0.01 else 'decreasing' if trend < -0.01 else 'stable'

            analysis['pressure_stability'] = 1.0 - (np.std(pressures) / max(pressures) if max(pressures) > 0 else 0)

        return analysis

    def _generate_activation_analysis(self, context_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate context activation analysis."""
        history = self.get_context_history(context_id, limit=100)

        activation_events = [e for e in history if e['event_type'] in ['activated', 'deactivated']]

        analysis = {
            'total_activation_events': len(activation_events),
            'activation_frequency': 0.0,
            'average_active_duration': 0.0,
            'activation_patterns': {},
            'deactivation_triggers': []
        }

        if activation_events:
            # Calculate activation frequency
            if len(history) > 0:
                analysis['activation_frequency'] = len(activation_events) / len(history)

            # Analyze activation durations
            durations = []
            current_activation = None

            for event in activation_events:
                if event['event_type'] == 'activated':
                    current_activation = event['timestamp']
                elif event['event_type'] == 'deactivated' and current_activation:
                    duration = (event['timestamp'] - current_activation).total_seconds()
                    durations.append(duration)
                    current_activation = None

            if durations:
                analysis['average_active_duration'] = sum(durations) / len(durations)

        return analysis

    def _generate_interaction_analysis(self, context_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate context interaction analysis."""
        interactions = self.context_interactions.get(context_id, [])

        analysis = {
            'total_interactions': len(interactions),
            'interaction_types': self._count_interaction_types(interactions),
            'interaction_partners': set(),
            'interaction_intensity': 0.0,
            'mutual_effects': []
        }

        if interactions:
            # Collect interaction partners
            for interaction in interactions:
                partners = interaction.get('partners', [])
                analysis['interaction_partners'].update(partners)

            analysis['interaction_partners'] = list(analysis['interaction_partners'])

            # Calculate interaction intensity
            intensities = [i.get('intensity', 1.0) for i in interactions]
            analysis['interaction_intensity'] = sum(intensities) / len(intensities)

        return analysis

    def _generate_context_impact_assessment(self, context_id: int, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate context impact assessment."""
        history = self.get_context_history(context_id, limit=200)
        monitoring = self.context_monitoring.get(context_id, [])

        assessment = {
            'impact_duration': self._calculate_context_lifespan(history),
            'affected_entities_over_time': [],
            'cumulative_impact': 0.0,
            'impact_efficiency': 0.0,
            'side_effects': [],
            'long_term_effects': {}
        }

        # Calculate cumulative impact
        pressure_applications = [e for e in monitoring if e['data_type'] == 'pressure_applied']
        for app in pressure_applications:
            assessment['cumulative_impact'] += app['data'].get('pressure_applied', 0)

        return assessment

    def _log_context_event(self, context_id: int, event_type: str, event_data: Dict[str, Any]):
        """Log a context event for history tracking."""
        event = {
            'event_id': str(uuid.uuid4()),
            'context_id': context_id,
            'event_type': event_type,
            'timestamp': datetime.utcnow(),
            'data': event_data
        }

        self.context_history[context_id].append(event)

        # Maintain history size limits
        if len(self.context_history[context_id]) > 1000:
            self.context_history[context_id] = self.context_history[context_id][-500:]

    def _log_context_monitoring(self, context_id: int, data_type: str, data: Dict[str, Any]):
        """Log monitoring data for analytics."""
        monitoring_entry = {
            'timestamp': datetime.utcnow(),
            'data_type': data_type,
            'data': data
        }

        self.context_monitoring[context_id].append(monitoring_entry)

        # Maintain monitoring data limits
        if len(self.context_monitoring[context_id]) > 1000:
            self.context_monitoring[context_id] = self.context_monitoring[context_id][-500:]

    def _get_latest_monitoring_data(self, context_id: int) -> Optional[Dict[str, Any]]:
        """Get the latest monitoring data for a context."""
        if context_id not in self.context_monitoring or not self.context_monitoring[context_id]:
            return None

        return self.context_monitoring[context_id][-1]['data']

    def get_context_history(self, context_id: int, limit: Optional[int] = None,
                           event_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve context event history.

        Args:
            context_id: ID of context
            limit: Maximum number of events to return
            event_types: Filter by event types

        Returns:
            Context history
        """
        if context_id not in self.context_history:
            return []

        history = self.context_history[context_id]

        # Apply event type filter
        if event_types:
            history = [event for event in history if event.get('event_type') in event_types]

        # Apply limit
        if limit:
            history = history[-limit:]  # Get most recent

        return history

    def _analyze_activation_patterns(self, contexts_info: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze activation patterns across multiple contexts."""
        patterns = {
            'simultaneous_activations': 0,
            'sequential_activations': 0,
            'activation_sequences': [],
            'temporal_clustering': {}
        }

        # This would require more sophisticated analysis of activation timestamps
        active_contexts = [c for c in contexts_info if c.get('status') == 'active']
        patterns['simultaneous_activations'] = len(active_contexts)

        return patterns

    def _calculate_interference_effects(self, contexts_info: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate interference effects between contexts."""
        effects = {
            'pressure_interference': 0.0,
            'activation_conflicts': 0,
            'resource_competition': 0.0,
            'cascade_effects': []
        }

        # Calculate pressure interference
        total_pressure = sum(c.get('current_pressure', 0.0) for c in contexts_info)
        if len(contexts_info) > 1:
            avg_pressure = total_pressure / len(contexts_info)
            effects['pressure_interference'] = total_pressure - avg_pressure  # Amplification effect

        return effects

    def _generate_interaction_recommendations(self, interference_effects: Dict[str, Any]) -> List[str]:
        """Generate recommendations for context interactions."""
        recommendations = []

        if interference_effects.get('pressure_interference', 0) > 1.0:
            recommendations.append("Consider staggering context activations to reduce pressure amplification")

        if interference_effects.get('activation_conflicts', 0) > 0:
            recommendations.append("Resolve activation conflicts by adjusting activation thresholds")

        return recommendations

    def _analyze_historical_emergence_patterns(self, db: Session = None) -> Dict[str, Any]:
        """Analyze historical context emergence patterns."""
        patterns = {
            'common_triggers': [],
            'emergence_frequencies': {},
            'predictive_indicators': [],
            'seasonal_patterns': {}
        }

        # This would analyze historical context creation and activation data
        # For now, return basic structure

        return patterns

    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate linear trend slope."""
        if len(values) < 2:
            return 0.0

        import numpy as np
        x = list(range(len(values)))
        slope = np.polyfit(x, values, 1)[0]
        return float(slope)

    def _count_interaction_types(self, interactions: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count different types of context interactions."""
        counts = defaultdict(int)
        for interaction in interactions:
            int_type = interaction.get('interaction_type', 'unknown')
            counts[int_type] += 1
        return dict(counts)

    def _calculate_context_lifespan(self, history: List[Dict[str, Any]]) -> float:
        """Calculate the total lifespan of context activity."""
        if not history:
            return 0.0

        activation_events = [e for e in history if e['event_type'] == 'activated']
        deactivation_events = [e for e in history if e['event_type'] == 'deactivated']

        if not activation_events:
            return 0.0

        # Calculate total active time
        total_active_time = 0.0
        active_start = None

        # Sort events by timestamp
        all_events = sorted(history, key=lambda x: x['timestamp'])

        for event in all_events:
            if event['event_type'] == 'activated':
                active_start = event['timestamp']
            elif event['event_type'] == 'deactivated' and active_start:
                duration = (event['timestamp'] - active_start).total_seconds()
                total_active_time += duration
                active_start = None

        return total_active_time

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get service performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
