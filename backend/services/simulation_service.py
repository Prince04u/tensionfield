"""
TensionField Simulation Service

Comprehensive simulation management service providing scenario execution,
timestep orchestration, state management, and simulation analytics.

Target: Complete simulation lifecycle management with advanced features.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import logging
from datetime import datetime
from collections import defaultdict
import uuid
import asyncio

from ..simulation.timestep_engine import TimestepEngine
from ..simulation.scenario_engine import ScenarioEngine
from ..simulation.history_engine import HistoryEngine
from ..simulation.snapshot_engine import SnapshotEngine
from ..models import SimulationState
from ..db import Scenario
from ..schemas import ScenarioCreate, ScenarioRunRequest
from ..db import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class SimulationService:
    """
    Comprehensive simulation service handling:

    - Scenario management and execution
    - Timestep orchestration and control
    - Simulation state management
    - History and snapshot operations
    - Performance monitoring and analytics
    - Multi-scenario coordination
    """

    def __init__(self):
        self.timestep_engine = TimestepEngine()
        self.scenario_engine = ScenarioEngine()
        self.history_engine = HistoryEngine()
        self.snapshot_engine = SnapshotEngine()

        self.active_simulations = {}  # simulation_id -> simulation_data
        self.simulation_history = defaultdict(list)  # simulation_id -> history_entries
        self.simulation_monitoring = defaultdict(list)  # simulation_id -> monitoring_entries
        self.scenario_templates = self._load_scenario_templates()

        self.performance_metrics = {
            "simulations_started": 0,
            "simulations_completed": 0,
            "timesteps_executed": 0,
            "scenarios_created": 0,
            "snapshots_created": 0,
            "history_entries_recorded": 0,
            "performance_analyses": 0,
            "error_recoveries": 0,
            "optimization_runs": 0
        }

    def create_scenario(self, scenario_data: ScenarioCreate, db: Session) -> Dict[str, Any]:
        """
        Create a new simulation scenario.

        Args:
            scenario_data: Scenario creation data
            db: Database session

        Returns:
            Created scenario information
        """
        self.performance_metrics["scenarios_created"] += 1

        # Use scenario engine to create scenario
        scenario_config = {
            'name': scenario_data.name,
            'description': scenario_data.description,
            'actor': scenario_data.actor.dict() if hasattr(scenario_data.actor, 'dict') else scenario_data.actor,
            'roles': [role.dict() if hasattr(role, 'dict') else role for role in scenario_data.roles],
            'obligations': [obl.dict() if hasattr(obl, 'dict') else obl for obl in scenario_data.obligations],
            'contexts': scenario_data.contexts or [],
            'max_steps': scenario_data.max_steps,
            'dt': scenario_data.dt,
            'termination_conditions': scenario_data.termination_conditions
        }

        scenario_result = self.scenario_engine.create_scenario(scenario_config)

        if scenario_result['status'] != 'validated':
            return {
                'error': 'Scenario validation failed',
                'validation_errors': scenario_result.get('validation_errors', []),
                'warnings': scenario_result.get('warnings', [])
            }

        # Create database record
        db_scenario = Scenario(
            name=scenario_data.name,
            description=scenario_data.description,
            config=scenario_config,
            status='created',
            created_by=scenario_data.created_by
        )

        db.add(db_scenario)
        db.commit()
        db.refresh(db_scenario)

        # Store scenario information
        scenario_info = {
            'scenario_id': db_scenario.id,
            'name': db_scenario.name,
            'description': db_scenario.description,
            'status': db_scenario.status,
            'created_at': db_scenario.created_at,
            'config': scenario_config,
            'validation_status': scenario_result['status']
        }

        return {
            'scenario_id': db_scenario.id,
            'status': 'created',
            'scenario_info': scenario_info,
            'validation_warnings': scenario_result.get('warnings', [])
        }

    async def run_scenario(self, scenario_id: int, run_request: ScenarioRunRequest,
                          db: Session) -> Dict[str, Any]:
        """
        Execute a simulation scenario.

        Args:
            scenario_id: ID of scenario to run
            run_request: Run parameters
            db: Database session

        Returns:
            Execution result
        """
        self.performance_metrics["simulations_started"] += 1

        # Get scenario from database
        db_scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
        if not db_scenario:
            return {'error': 'Scenario not found'}

        if db_scenario.status != 'created':
            return {'error': f'Scenario status is {db_scenario.status}, cannot run'}

        # Update scenario status
        db_scenario.status = 'running'
        db_scenario.started_at = datetime.utcnow()
        db.commit()

        simulation_id = str(uuid.uuid4())

        try:
            # Execute scenario through engine
            execution_result = await self.scenario_engine.execute_scenario(str(scenario_id))

            if execution_result['status'] == 'completed':
                self.performance_metrics["simulations_completed"] += 1

                # Update scenario status
                db_scenario.status = 'completed'
                db_scenario.completed_at = datetime.utcnow()
                db_scenario.results = execution_result.get('simulation_results', {})
                db.commit()

                # Record simulation history
                self._record_simulation_history(simulation_id, 'completed', execution_result)

                return {
                    'simulation_id': simulation_id,
                    'scenario_id': scenario_id,
                    'status': 'completed',
                    'execution_time': execution_result.get('total_steps', 0),
                    'results_summary': self._create_results_summary(execution_result)
                }

            else:
                # Handle execution failure
                db_scenario.status = 'failed'
                db_scenario.error_message = execution_result.get('error', 'Unknown error')
                db.commit()

                self._record_simulation_history(simulation_id, 'failed', execution_result)

                return {
                    'simulation_id': simulation_id,
                    'scenario_id': scenario_id,
                    'status': 'failed',
                    'error': execution_result.get('error', 'Unknown error')
                }

        except Exception as e:
            logger.error(f"Scenario execution failed: {e}")

            # Update scenario status
            db_scenario.status = 'failed'
            db_scenario.error_message = str(e)
            db.commit()

            self._record_simulation_history(simulation_id, 'failed', {'error': str(e)})

            return {
                'simulation_id': simulation_id,
                'scenario_id': scenario_id,
                'status': 'failed',
                'error': str(e)
            }

    def get_simulation_state(self, simulation_id: str, step: Optional[int] = None) -> Dict[str, Any]:
        """
        Get simulation state at a specific step.

        Args:
            simulation_id: ID of simulation
            step: Step number (latest if None)

        Returns:
            Simulation state
        """
        # Try to get from active simulations
        if simulation_id in self.active_simulations:
            sim_data = self.active_simulations[simulation_id]
            if step is None:
                return sim_data.get('current_state', {})

            # Find state at specific step
            history = sim_data.get('state_history', [])
            for state_entry in reversed(history):
                if state_entry.get('step') == step:
                    return state_entry

        # Try to get from history engine
        history_entries = self.history_engine.get_simulation_history(simulation_id, {'entry_type': ['timestep']})

        if step is None and history_entries:
            # Return latest state
            latest_entry = max(history_entries, key=lambda x: x['timestamp'])
            return latest_entry.get('data', {})

        # Find specific step
        for entry in history_entries:
            if entry['data'].get('step') == step:
                return entry['data']

        return {'error': 'Simulation state not found'}

    def create_simulation_snapshot(self, simulation_id: str, snapshot_type: str = 'full',
                                 metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a snapshot of the current simulation state.

        Args:
            simulation_id: ID of simulation
            snapshot_type: Type of snapshot
            metadata: Additional metadata

        Returns:
            Snapshot creation result
        """
        self.performance_metrics["snapshots_created"] += 1

        # Get current simulation state
        current_state = self.get_simulation_state(simulation_id)
        if 'error' in current_state:
            return current_state

        # Convert to SimulationState object (simplified)
        simulation_state = self._create_simulation_state_from_data(current_state)

        # Create snapshot
        snapshot_id = self.snapshot_engine.create_snapshot(
            simulation_state, snapshot_type, metadata
        )

        # Record snapshot creation
        self._record_simulation_history(simulation_id, 'snapshot_created', {
            'snapshot_id': snapshot_id,
            'snapshot_type': snapshot_type,
            'metadata': metadata
        })

        return {
            'snapshot_id': snapshot_id,
            'simulation_id': simulation_id,
            'status': 'created',
            'snapshot_type': snapshot_type
        }

    def restore_simulation_snapshot(self, snapshot_id: str) -> Dict[str, Any]:
        """
        Restore simulation state from a snapshot.

        Args:
            snapshot_id: ID of snapshot to restore

        Returns:
            Restoration result
        """
        # Restore snapshot
        restored_state = self.snapshot_engine.restore_snapshot(snapshot_id)

        simulation_id = str(uuid.uuid4())

        # Store as active simulation
        self.active_simulations[simulation_id] = {
            'simulation_id': simulation_id,
            'restored_from': snapshot_id,
            'current_state': self._serialize_simulation_state(restored_state),
            'state_history': [self._serialize_simulation_state(restored_state)],
            'created_at': datetime.utcnow(),
            'status': 'restored'
        }

        # Record restoration
        self._record_simulation_history(simulation_id, 'restored_from_snapshot', {
            'snapshot_id': snapshot_id,
            'restored_state': self._serialize_simulation_state(restored_state)
        })

        return {
            'simulation_id': simulation_id,
            'status': 'restored',
            'snapshot_id': snapshot_id,
            'current_state': self._serialize_simulation_state(restored_state)
        }

    async def execute_parameter_sweep(self, base_scenario_config: Dict[str, Any],
                                      parameter_space: Dict[str, List[Any]]) -> Dict[str, Any]:
        """
        Execute parameter sweep across simulation scenarios.

        Args:
            base_scenario_config: Base scenario configuration
            parameter_space: Parameters to sweep over

        Returns:
            Parameter sweep results
        """
        self.performance_metrics["optimization_runs"] += 1

        # Use scenario engine for parameter sweep
        sweep_results = await self.scenario_engine.execute_parameter_sweep(base_scenario_config, parameter_space)

        # Record sweep execution
        sweep_id = str(uuid.uuid4())
        self._record_simulation_history(sweep_id, 'parameter_sweep_completed', sweep_results)

        return {
            'sweep_id': sweep_id,
            'status': 'completed',
            'results': sweep_results
        }

    def compare_simulations(self, simulation_ids: List[str], comparison_criteria: List[str] = None) -> Dict[str, Any]:
        """
        Compare multiple simulations.

        Args:
            simulation_ids: IDs of simulations to compare
            comparison_criteria: Criteria for comparison

        Returns:
            Comparison results
        """
        # Use scenario engine for comparison
        comparison_results = self.scenario_engine.compare_scenarios(simulation_ids, comparison_criteria)

        # Record comparison
        comparison_id = str(uuid.uuid4())
        self._record_simulation_history(comparison_id, 'simulation_comparison_completed', comparison_results)

        return {
            'comparison_id': comparison_id,
            'status': 'completed',
            'results': comparison_results
        }

    def get_simulation_analytics(self, simulation_id: str, analytics_type: str,
                               parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate simulation analytics.

        Args:
            simulation_id: ID of simulation
            analytics_type: Type of analytics
            parameters: Analytics parameters

        Returns:
            Analytics results
        """
        self.performance_metrics["performance_analyses"] += 1

        # Use history engine for analytics
        analytics_result = self.history_engine.analyze_history(simulation_id, analytics_type, parameters)

        return {
            'simulation_id': simulation_id,
            'analytics_type': analytics_type,
            'results': analytics_result
        }

    def get_simulation_history(self, simulation_id: str, filters: Optional[Dict[str, Any]] = None,
                             limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get simulation history with optional filtering.

        Args:
            simulation_id: ID of simulation
            filters: Optional filters
            limit: Maximum entries to return

        Returns:
            Simulation history
        """
        return self.history_engine.get_simulation_history(simulation_id, filters, limit)

    def replay_simulation(self, simulation_id: str, start_step: Optional[int] = None,
                         end_step: Optional[int] = None, step_interval: int = 1) -> Dict[str, Any]:
        """
        Create a replay of simulation execution.

        Args:
            simulation_id: ID of simulation
            start_step: Starting step
            end_step: Ending step
            step_interval: Step interval

        Returns:
            Replay data
        """
        replay_data = self.history_engine.create_replay(simulation_id, start_step, end_step, step_interval)

        return {
            'simulation_id': simulation_id,
            'replay_data': replay_data
        }

    def get_simulation_snapshots(self, simulation_id: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Get all snapshots for a simulation.

        Args:
            simulation_id: ID of simulation
            filters: Optional filters

        Returns:
            List of snapshots
        """
        return self.snapshot_engine.get_simulation_snapshots(simulation_id, filters)

    def pause_simulation(self, simulation_id: str) -> Dict[str, Any]:
        """
        Pause a running simulation.

        Args:
            simulation_id: ID of simulation

        Returns:
            Pause result
        """
        if simulation_id not in self.active_simulations:
            return {'error': 'Simulation not found or not active'}

        sim_data = self.active_simulations[simulation_id]
        if sim_data['status'] != 'running':
            return {'error': f'Simulation status is {sim_data["status"]}, cannot pause'}

        sim_data['status'] = 'paused'
        sim_data['paused_at'] = datetime.utcnow()

        # Record pause event
        self._record_simulation_history(simulation_id, 'paused', {
            'paused_at': sim_data['paused_at']
        })

        return {
            'simulation_id': simulation_id,
            'status': 'paused'
        }

    def resume_simulation(self, simulation_id: str) -> Dict[str, Any]:
        """
        Resume a paused simulation.

        Args:
            simulation_id: ID of simulation

        Returns:
            Resume result
        """
        if simulation_id not in self.active_simulations:
            return {'error': 'Simulation not found or not active'}

        sim_data = self.active_simulations[simulation_id]
        if sim_data['status'] != 'paused':
            return {'error': f'Simulation status is {sim_data["status"]}, cannot resume'}

        sim_data['status'] = 'running'
        sim_data['resumed_at'] = datetime.utcnow()

        pause_duration = (sim_data['resumed_at'] - sim_data['paused_at']).total_seconds()

        # Record resume event
        self._record_simulation_history(simulation_id, 'resumed', {
            'resumed_at': sim_data['resumed_at'],
            'pause_duration': pause_duration
        })

        return {
            'simulation_id': simulation_id,
            'status': 'resumed',
            'pause_duration': pause_duration
        }

    def stop_simulation(self, simulation_id: str, reason: str = 'user_request') -> Dict[str, Any]:
        """
        Stop a running simulation.

        Args:
            simulation_id: ID of simulation
            reason: Reason for stopping

        Returns:
            Stop result
        """
        if simulation_id not in self.active_simulations:
            return {'error': 'Simulation not found or not active'}

        sim_data = self.active_simulations[simulation_id]
        if sim_data['status'] not in ['running', 'paused']:
            return {'error': f'Simulation status is {sim_data["status"]}, cannot stop'}

        sim_data['status'] = 'stopped'
        sim_data['stopped_at'] = datetime.utcnow()
        sim_data['stop_reason'] = reason

        # Create final snapshot
        final_snapshot = self.create_simulation_snapshot(simulation_id, 'full', {
            'stop_reason': reason,
            'final_state': True
        })

        # Record stop event
        self._record_simulation_history(simulation_id, 'stopped', {
            'stopped_at': sim_data['stopped_at'],
            'stop_reason': reason,
            'final_snapshot_id': final_snapshot.get('snapshot_id')
        })

        return {
            'simulation_id': simulation_id,
            'status': 'stopped',
            'stop_reason': reason,
            'final_snapshot': final_snapshot
        }

    def get_simulation_performance(self, simulation_id: str) -> Dict[str, Any]:
        """
        Get comprehensive simulation performance metrics.

        Args:
            simulation_id: ID of simulation

        Returns:
            Performance metrics
        """
        performance_data = {
            'timestep_engine': self.timestep_engine.get_performance_metrics(),
            'scenario_engine': self.scenario_engine.get_performance_metrics(),
            'history_engine': self.history_engine.get_performance_metrics(),
            'snapshot_engine': self.snapshot_engine.get_performance_metrics(),
            'simulation_service': self.performance_metrics.copy()
        }

        # Add simulation-specific metrics
        if simulation_id in self.active_simulations:
            sim_data = self.active_simulations[simulation_id]
            performance_data['simulation_specific'] = {
                'status': sim_data['status'],
                'created_at': sim_data['created_at'],
                'current_step': sim_data.get('current_step', 0),
                'total_runtime': (datetime.utcnow() - sim_data['created_at']).total_seconds()
            }

        return performance_data

    def optimize_simulation_parameters(self, simulation_id: str, optimization_targets: List[str]) -> Dict[str, Any]:
        """
        Optimize simulation parameters for better performance.

        Args:
            simulation_id: ID of simulation
            optimization_targets: Targets for optimization

        Returns:
            Optimization results
        """
        self.performance_metrics["optimization_runs"] += 1

        optimization_results = {
            'simulation_id': simulation_id,
            'optimization_targets': optimization_targets,
            'recommendations': [],
            'parameter_changes': {},
            'expected_improvements': {}
        }

        # Analyze current performance
        current_performance = self.get_simulation_performance(simulation_id)

        # Generate optimization recommendations
        for target in optimization_targets:
            if target == 'memory_usage':
                optimization_results['recommendations'].append(
                    "Consider increasing snapshot intervals to reduce memory usage"
                )
                optimization_results['parameter_changes']['snapshot_interval'] = 50

            elif target == 'execution_speed':
                optimization_results['recommendations'].append(
                    "Consider reducing history detail level for faster execution"
                )
                optimization_results['parameter_changes']['history_detail_level'] = 'minimal'

            elif target == 'storage_efficiency':
                optimization_results['recommendations'].append(
                    "Enable compression for snapshots and history data"
                )
                optimization_results['parameter_changes']['enable_compression'] = True

        return optimization_results

    def _record_simulation_history(self, simulation_id: str, event_type: str, event_data: Dict[str, Any]):
        """Record simulation history event."""
        self.performance_metrics["history_entries_recorded"] += 1

        history_entry = {
            'event_id': str(uuid.uuid4()),
            'simulation_id': simulation_id,
            'event_type': event_type,
            'timestamp': datetime.utcnow(),
            'data': event_data
        }

        self.simulation_history[simulation_id].append(history_entry)

        # Maintain history size limits
        if len(self.simulation_history[simulation_id]) > 1000:
            self.simulation_history[simulation_id] = self.simulation_history[simulation_id][-500:]

        # Also record in history engine
        self.history_engine.record_history_entry(simulation_id, event_type, event_data)

    def _create_results_summary(self, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of simulation execution results."""
        simulation_results = execution_result.get('simulation_results', {})
        final_state = simulation_results.get('final_state', {})

        summary = {
            'total_steps': execution_result.get('total_steps', 0),
            'execution_time_seconds': execution_result.get('total_steps', 0),  # Simplified
            'final_tension': final_state.get('final_tension', 0.0),
            'successful_obligations': final_state.get('system_summary', {}).get('successful_obligations', 0),
            'total_obligations': len(final_state.get('obligation_final_states', {})),
            'actor_final_coherence': final_state.get('actor_final_state', {}).get('coherence', 1.0),
            'simulation_status': execution_result['status'],
            'key_events': []  # Would extract from monitoring data
        }

        return summary

    def _create_simulation_state_from_data(self, state_data: Dict[str, Any]) -> SimulationState:
        """Create SimulationState object from data dictionary."""
        # This is a simplified conversion - in practice would need full mapping
        simulation_state = SimulationState(
            simulation_id=state_data.get('simulation_id', str(uuid.uuid4())),
            name=f"Snapshot_{datetime.utcnow().isoformat()}",
            actor_state=None  # Would need to reconstruct
        )

        # Set basic properties
        simulation_state.current_step = state_data.get('current_step', 0)
        simulation_state.total_tension = state_data.get('total_tension', 0.0)
        simulation_state.status = state_data.get('status', 'unknown')

        return simulation_state

    def _serialize_simulation_state(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Serialize SimulationState to dictionary."""
        return {
            'simulation_id': simulation_state.simulation_id,
            'current_step': simulation_state.current_step,
            'total_tension': simulation_state.total_tension,
            'status': simulation_state.status,
            'actor_state': simulation_state.actor_state.__dict__ if simulation_state.actor_state else {},
            'role_states': {k: v.__dict__ for k, v in simulation_state.role_states.items()},
            'obligation_states': {k: v.__dict__ for k, v in simulation_state.obligation_states.items()},
            'context_states': {k: v.__dict__ for k, v in simulation_state.context_states.items()},
            'active_conflicts': [c.__dict__ for c in simulation_state.active_conflicts],
            'resolved_conflicts': [c.__dict__ for c in simulation_state.resolved_conflicts]
        }

    def _load_scenario_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load predefined scenario templates."""
        templates = {
            'basic_role_conflict': {
                'name': 'Basic Role Conflict',
                'description': 'Simple scenario with conflicting roles',
                'config': {
                    'actor': {'name': 'TestActor', 'base_capacity': 1.0},
                    'roles': [
                        {'name': 'Employee', 'priority': 0.7, 'cost_factor': 0.4},
                        {'name': 'Caregiver', 'priority': 0.8, 'cost_factor': 0.5}
                    ],
                    'obligations': [
                        {'name': 'WorkTask', 'load': 0.6, 'assigned_roles': ['Employee']},
                        {'name': 'FamilyTask', 'load': 0.5, 'assigned_roles': ['Caregiver']}
                    ],
                    'max_steps': 500
                }
            },
            'complex_identity_crisis': {
                'name': 'Complex Identity Crisis',
                'description': 'Multi-role scenario with identity strain',
                'config': {
                    'actor': {'name': 'ComplexActor', 'base_capacity': 1.2},
                    'roles': [
                        {'name': 'Manager', 'priority': 0.9, 'cost_factor': 0.6},
                        {'name': 'Parent', 'priority': 0.8, 'cost_factor': 0.4},
                        {'name': 'Friend', 'priority': 0.6, 'cost_factor': 0.3}
                    ],
                    'obligations': [
                        {'name': 'ProjectDeadline', 'load': 0.8, 'deadline': 200, 'assigned_roles': ['Manager']},
                        {'name': 'Childcare', 'load': 0.6, 'assigned_roles': ['Parent']},
                        {'name': 'SocialEvent', 'load': 0.4, 'assigned_roles': ['Friend']}
                    ],
                    'max_steps': 1000
                }
            }
        }

        return templates

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get service performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
