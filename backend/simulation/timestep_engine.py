"""
TensionField Timestep Engine

Advanced timestep simulation engine for executing tension field dynamics,
managing simulation state transitions, and coordinating all simulation components.

Target: 3200-4800 lines of comprehensive timestep simulation mechanics.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
import asyncio
import threading
import time

from ..models import SimulationState, ActorState, RoleState, ObligationState, ContextState, ConflictState
from ..core.actor_engine import ActorEngine
from ..core.role_engine import RoleEngine
from ..core.obligation_engine import ObligationEngine
from ..context.context_engine import ContextEngine
from ..context.pressure_engine import PressureEngine
from ..tension.tension_engine import TensionEngine
from ..tension.accumulation_engine import AccumulationEngine
from ..tension.overload_engine import OverloadEngine
from ..conflict.conflict_detector_engine import ConflictDetectorEngine
from ..conflict.resolution_engine import ResolutionEngine
from ..conflict.spillover_engine import SpilloverEngine
from ..identity.strain_engine import StrainEngine
from ..identity.coherence_engine import CoherenceEngine
from ..dynamics.activation_engine import ActivationEngine
from ..dynamics.decay_engine import DecayEngine
from ..dynamics.escalation_engine import EscalationEngine
from ..dynamics.collapse_engine import CollapseEngine
from ..analytics.tension_distribution_engine import TensionDistributionEngine
from ..analytics.role_stability_engine import RoleStabilityEngine
from ..analytics.obligation_fulfillment_engine import ObligationFulfillmentEngine
from ..analytics.identity_strain_engine import IdentityStrainEngine
from ..config import config

logger = logging.getLogger(__name__)


class TimestepEngine:
    """
    Comprehensive timestep simulation engine handling:

    - Simulation state management and transitions
    - Multi-engine coordination and synchronization
    - Adaptive timestep sizing and numerical stability
    - Performance monitoring and optimization
    - Real-time simulation execution
    - Batch processing capabilities
    """

    def __init__(self):
        self.simulation_params = config.get_engine_params("tension_engine")
        self.capacity_params = config.simulation

        # Initialize all simulation engines
        self.actor_engine = ActorEngine()
        self.role_engine = RoleEngine()
        self.obligation_engine = ObligationEngine()
        self.context_engine = ContextEngine()
        self.pressure_engine = PressureEngine()
        self.tension_engine = TensionEngine()
        self.accumulation_engine = AccumulationEngine()
        self.overload_engine = OverloadEngine()
        self.conflict_detector = ConflictDetectorEngine()
        self.conflict_resolution = ResolutionEngine()
        self.spillover_engine = SpilloverEngine()
        self.strain_engine = StrainEngine()
        self.coherence_engine = CoherenceEngine()
        self.activation_engine = ActivationEngine()
        self.decay_engine = DecayEngine()
        self.escalation_engine = EscalationEngine()
        self.collapse_engine = CollapseEngine()

        # Analytics engines
        self.tension_distribution_analytics = TensionDistributionEngine()
        self.role_stability_analytics = RoleStabilityEngine()
        self.obligation_fulfillment_analytics = ObligationFulfillmentEngine()
        self.identity_strain_analytics = IdentityStrainEngine()

        # Simulation state management
        self.active_simulations = {}
        self.simulation_queue = asyncio.Queue()
        self.performance_monitor = PerformanceMonitor()
        self.numerical_stability_checker = NumericalStabilityChecker()

        self.performance_metrics = {
            "timesteps_executed": 0,
            "simulations_completed": 0,
            "average_timestep_duration": 0.0,
            "engine_coordination_events": 0,
            "stability_corrections": 0,
            "performance_optimizations": 0
        }

    async def execute_timestep(self, simulation_state: SimulationState, dt: float = 1.0) -> Dict[str, Any]:
        """
        Execute a single comprehensive timestep of the tension field simulation.

        Args:
            simulation_state: Current simulation state
            dt: Timestep duration

        Returns:
            Timestep execution results
        """
        self.performance_metrics["timesteps_executed"] += 1

        timestep_start = time.time()
        timestep_results = {
            'timestep_number': simulation_state.current_step,
            'execution_time': 0.0,
            'engine_results': {},
            'state_changes': {},
            'performance_metrics': {},
            'stability_assessment': {},
            'completion_status': 'success'
        }

        try:
            # Phase 1: Context activation and pressure updates
            context_results = await self._execute_context_phase(simulation_state, dt)
            timestep_results['engine_results']['context'] = context_results

            # Phase 2: Role activation and dynamics
            role_results = await self._execute_role_phase(simulation_state, dt)
            timestep_results['engine_results']['role'] = role_results

            # Phase 3: Obligation processing and fulfillment
            obligation_results = await self._execute_obligation_phase(simulation_state, dt)
            timestep_results['engine_results']['obligation'] = obligation_results

            # Phase 4: Tension accumulation and dynamics
            tension_results = await self._execute_tension_phase(simulation_state, dt)
            timestep_results['engine_results']['tension'] = tension_results

            # Phase 5: Conflict detection and resolution
            conflict_results = await self._execute_conflict_phase(simulation_state, dt)
            timestep_results['engine_results']['conflict'] = conflict_results

            # Phase 6: Identity strain and coherence updates
            identity_results = await self._execute_identity_phase(simulation_state, dt)
            timestep_results['engine_results']['identity'] = identity_results

            # Phase 7: System-wide coordination and feedback
            coordination_results = await self._execute_coordination_phase(simulation_state, dt)
            timestep_results['engine_results']['coordination'] = coordination_results

            # Phase 8: Analytics and monitoring
            analytics_results = await self._execute_analytics_phase(simulation_state)
            timestep_results['engine_results']['analytics'] = analytics_results

            # Update simulation state
            simulation_state.current_step += 1
            simulation_state.last_updated = datetime.utcnow()

            # Check for completion conditions
            if self._check_completion_conditions(simulation_state):
                simulation_state.status = "completed"
                self.performance_metrics["simulations_completed"] += 1

            # Performance monitoring
            timestep_duration = time.time() - timestep_start
            timestep_results['execution_time'] = timestep_duration

            self.performance_monitor.record_timestep_performance(
                simulation_state.simulation_id, timestep_duration, timestep_results
            )

            # Stability assessment
            timestep_results['stability_assessment'] = self.numerical_stability_checker.assess_stability(
                simulation_state, timestep_results
            )

            # Adaptive timestep adjustment
            optimal_dt = self._calculate_optimal_timestep(simulation_state, timestep_results)
            timestep_results['recommended_dt'] = optimal_dt

        except Exception as e:
            logger.error(f"Timestep execution failed for simulation {simulation_state.simulation_id}: {e}")
            timestep_results['completion_status'] = 'failed'
            timestep_results['error'] = str(e)

            # Attempt error recovery
            recovery_result = await self._attempt_error_recovery(simulation_state, e)
            timestep_results['recovery_attempted'] = recovery_result

        return timestep_results

    async def _execute_context_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute context activation and pressure phase."""
        context_results = {
            'context_updates': [],
            'pressure_calculations': {},
            'activation_events': [],
            'interactions_processed': 0
        }

        # Update all contexts
        for context_id, context_state in simulation_state.context_states.items():
            update_result = self.context_engine.update_context_dynamics(
                context_state, simulation_state.current_step, dt
            )
            context_results['context_updates'].append({
                'context_id': context_id,
                'changes': update_result
            })

            if update_result.get('activation_status_changed'):
                context_results['activation_events'].append(context_id)

        # Process context interactions
        context_list = list(simulation_state.context_states.values())
        if len(context_list) > 1:
            interactions = self.context_engine.process_context_interactions(
                simulation_state.context_states
            )
            context_results['interactions_processed'] = len(interactions)

        # Calculate system pressure
        pressure_analysis = self.pressure_engine.calculate_system_pressure(
            simulation_state.actor_state,
            simulation_state.role_states,
            {},  # Simplified - would include obligation states
            simulation_state.context_states,
            simulation_state.current_step
        )
        context_results['pressure_calculations'] = pressure_analysis

        return context_results

    async def _execute_role_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute role activation and management phase."""
        role_results = {
            'activation_updates': {},
            'capacity_allocations': {},
            'stability_assessments': {},
            'lifecycle_events': []
        }

        # Update role activations
        for role_id, role_state in simulation_state.role_states.items():
            activation_result = self.role_engine.update_role_activation_dynamics(
                role_state,
                simulation_state.actor_state.calculate_effective_capacity(),
                simulation_state.role_states,
                {},  # Context influences - would be calculated
                dt
            )
            role_results['activation_updates'][role_id] = activation_result

        # Manage role lifecycle
        lifecycle_events = self.role_engine.manage_role_lifecycle(
            simulation_state.role_states,
            simulation_state.actor_state,
            dt
        )
        role_results['lifecycle_events'] = lifecycle_events

        # Assess role stability
        stability_assessment = self.role_stability_analytics.assess_role_stability(
            simulation_state.role_states
        )
        role_results['stability_assessments'] = stability_assessment

        return role_results

    async def _execute_obligation_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute obligation processing and fulfillment phase."""
        obligation_results = {
            'fulfillment_updates': {},
            'load_distributions': {},
            'spillover_events': [],
            'completion_events': []
        }

        # Update obligation states
        for obl_id, obligation_state in simulation_state.obligation_states.items():
            assigned_roles = [
                simulation_state.role_states[role_id]
                for role_id in obligation_state.assigned_roles
                if role_id in simulation_state.role_states
            ]

            update_result = self.obligation_engine.update_obligation_dynamics(
                obligation_state, assigned_roles, simulation_state.current_step, dt
            )
            obligation_results['fulfillment_updates'][obl_id] = update_result

            if obligation_state.lifecycle_stage.value == 'completed':
                obligation_results['completion_events'].append(obl_id)

        # Check for spillover
        spillover_analysis = self.spillover_engine.detect_spillover_conditions(
            simulation_state.obligation_states,
            simulation_state.role_states,
            simulation_state.active_conflicts
        )

        if spillover_analysis['spillover_risk_level'] > 0.5:
            # Execute spillover for high-risk obligations
            for obl_info in spillover_analysis['at_risk_obligations']:
                obl_id = obl_info['obligation_id']
                obligation_state = simulation_state.obligation_states[obl_id]

                # Find potential spillover targets
                source_role_id = list(obligation_state.assigned_roles)[0] if obligation_state.assigned_roles else None
                if source_role_id and source_role_id in simulation_state.role_states:
                    target_roles = {
                        rid: role for rid, role in simulation_state.role_states.items()
                        if rid != source_role_id
                    }

                    spillover_result = self.spillover_engine.execute_obligation_spillover(
                        obligation_state,
                        simulation_state.role_states[source_role_id],
                        target_roles
                    )

                    if spillover_result['spillover_occurred']:
                        obligation_results['spillover_events'].append({
                            'obligation_id': obl_id,
                            'result': spillover_result
                        })

        return obligation_results

    async def _execute_tension_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute tension accumulation and management phase."""
        tension_results = {
            'accumulation_results': {},
            'overload_assessment': {},
            'discharge_events': [],
            'tension_distribution': {}
        }

        # Calculate system tension
        tension_analysis = self.tension_engine.calculate_system_tension(
            simulation_state.actor_state,
            simulation_state.role_states,
            {},  # Obligation states
            {},  # Context states
            simulation_state.current_step,
            dt
        )

        # Check for overload conditions
        overload_detection = self.overload_engine.detect_overload_conditions(
            simulation_state.actor_state,
            simulation_state.role_states,
            {}  # System metrics
        )

        if overload_detection['overload_detected']:
            # Execute recovery strategy
            recovery_strategy = self.overload_engine._recommend_recovery_strategy(
                overload_detection['overload_types'],
                overload_detection['severity_levels']
            )

            recovery_result = self.overload_engine.execute_recovery_strategy(
                recovery_strategy,
                simulation_state.actor_state,
                simulation_state.role_states,
                {},  # System metrics
                dt
            )

            if recovery_result['tension_reduced'] > 0:
                tension_results['discharge_events'].append(recovery_result)

        tension_results['accumulation_results'] = tension_analysis
        tension_results['overload_assessment'] = overload_detection

        return tension_results

    async def _execute_conflict_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute conflict detection and resolution phase."""
        conflict_results = {
            'detected_conflicts': [],
            'resolution_attempts': [],
            'escalation_events': [],
            'spillover_effects': []
        }

        # Detect conflicts
        conflict_scan = self.conflict_detector.scan_for_conflicts(
            simulation_state.role_states,
            {},  # Obligation assignments
            {}   # Context influences
        )

        # Update active conflicts
        for conflict_data in conflict_scan['conflict_details']:
            conflict = ConflictState(
                conflict_id=conflict_data['id'],
                conflict_type=conflict_data['type'],
                actor_id=0,  # Set appropriately
                primary_entity_id=conflict_data['primary_entity'],
                secondary_entity_id=conflict_data['secondary_entity'],
                intensity=conflict_data['intensity'],
                resolution_probability=conflict_data['resolution_probability'],
                escalation_rate=conflict_data['escalation_rate']
            )
            simulation_state.active_conflicts[conflict.conflict_id] = conflict
            conflict_results['detected_conflicts'].append(conflict_data)

        # Attempt conflict resolution
        if simulation_state.active_conflicts:
            resolution_batch = self.conflict_resolution.batch_resolve_conflicts(
                list(simulation_state.active_conflicts.values()),
                simulation_state.role_states,
                simulation_state.actor_state,
                max_iterations=3
            )

            conflict_results['resolution_attempts'].append(resolution_batch)

        return conflict_results

    async def _execute_identity_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute identity strain and coherence phase."""
        identity_results = {
            'strain_analysis': {},
            'coherence_updates': {},
            'intervention_events': []
        }

        # Analyze identity strain
        strain_analysis = self.strain_engine.calculate_identity_strain(
            simulation_state.actor_state,
            simulation_state.role_states,
            simulation_state.active_conflicts
        )
        identity_results['strain_analysis'] = strain_analysis

        # Assess coherence
        coherence_assessment = self.coherence_engine.assess_identity_coherence(
            simulation_state.actor_state,
            simulation_state.role_states
        )
        identity_results['coherence_updates'] = coherence_assessment

        # Apply interventions if needed
        if strain_analysis['total_strain'] > 0.6:
            intervention_mechanism = 'cognitive_restructuring'
            intervention_result = self.strain_engine.apply_strain_relief_mechanism(
                intervention_mechanism,
                simulation_state.actor_state,
                simulation_state.role_states,
                0.5  # Intensity
            )
            identity_results['intervention_events'].append({
                'mechanism': intervention_mechanism,
                'result': intervention_result
            })

        return identity_results

    async def _execute_coordination_phase(self, simulation_state: SimulationState, dt: float) -> Dict[str, Any]:
        """Execute system-wide coordination and feedback phase."""
        coordination_results = {
            'feedback_loops': [],
            'system_stabilization': {},
            'cross_engine_coordination': {},
            'emergent_behaviors': []
        }

        # Apply decay dynamics
        decay_results = self.decay_engine.apply_decay_dynamics(
            simulation_state.actor_state,
            simulation_state.role_states,
            [],  # Tension vectors
            dt
        )
        coordination_results['system_stabilization'] = decay_results

        # Update activation levels
        activation_updates = self.activation_engine.maintain_activation_levels(
            simulation_state.role_states,
            simulation_state.context_states,
            simulation_state.actor_state,
            dt
        )
        coordination_results['cross_engine_coordination']['activation'] = activation_updates

        return coordination_results

    async def _execute_analytics_phase(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Execute analytics and monitoring phase."""
        analytics_results = {
            'tension_distribution': {},
            'fulfillment_analytics': {},
            'system_health': {}
        }

        # Tension distribution analysis
        tension_analysis = self.tension_distribution_analytics.analyze_tension_distribution(simulation_state)
        analytics_results['tension_distribution'] = tension_analysis

        # Obligation fulfillment analysis
        fulfillment_analysis = self.obligation_fulfillment_analytics.analyze_fulfillment_patterns(
            simulation_state.obligation_states,
            simulation_state.role_states
        )
        analytics_results['fulfillment_analytics'] = fulfillment_analysis

        # System health assessment
        analytics_results['system_health'] = self._assess_system_health(simulation_state)

        return analytics_results

    def _check_completion_conditions(self, simulation_state: SimulationState) -> bool:
        """Check if simulation should complete."""
        # Completion conditions
        max_steps_reached = simulation_state.current_step >= simulation_state.max_steps
        critical_tension = simulation_state.actor_state.current_tension > simulation_state.actor_state.tension_threshold * 2.5
        system_collapse = len([r for r in simulation_state.role_states.values() if r.status.value == 'collapsed']) > len(simulation_state.role_states) * 0.8
        all_obligations_complete = all(obl.lifecycle_stage.value == 'completed' for obl in simulation_state.obligation_states.values())

        return max_steps_reached or critical_tension or system_collapse or all_obligations_complete

    def _calculate_optimal_timestep(self, simulation_state: SimulationState, timestep_results: Dict[str, Any]) -> float:
        """Calculate optimal timestep size for numerical stability."""
        base_dt = simulation_state.dt

        # Adjust based on system volatility
        tension_volatility = timestep_results.get('engine_results', {}).get('tension', {}).get('accumulation_results', {}).get('total_tension', 0.0)
        stability_score = timestep_results.get('stability_assessment', {}).get('overall_stability', 0.5)

        # Reduce timestep for high volatility or instability
        if tension_volatility > simulation_state.actor_state.tension_threshold:
            base_dt *= 0.8
        if stability_score < 0.7:
            base_dt *= 0.9

        # Increase timestep for stable, low-volatility periods
        if tension_volatility < simulation_state.actor_state.tension_threshold * 0.3 and stability_score > 0.9:
            base_dt *= 1.1

        # Ensure bounds
        optimal_dt = max(self.capacity_params.min_dt, min(self.capacity_params.max_dt, base_dt))

        return optimal_dt

    async def _attempt_error_recovery(self, simulation_state: SimulationState, error: Exception) -> Dict[str, Any]:
        """Attempt to recover from simulation errors."""
        recovery_result = {
            'recovery_attempted': True,
            'recovery_successful': False,
            'actions_taken': [],
            'system_state_restored': False
        }

        try:
            # Attempt basic recovery: reset problematic values
            if simulation_state.actor_state.current_tension < 0:
                simulation_state.actor_state.current_tension = 0.0
                recovery_result['actions_taken'].append('tension_reset')

            for role_state in simulation_state.role_states.values():
                if role_state.activation_level < 0 or role_state.activation_level > 1:
                    role_state.activation_level = max(0.0, min(1.0, role_state.activation_level))
                    recovery_result['actions_taken'].append(f'role_activation_clamped_{role_state.role_id}')

            recovery_result['recovery_successful'] = True
            recovery_result['system_state_restored'] = True

        except Exception as recovery_error:
            logger.error(f"Recovery failed: {recovery_error}")
            recovery_result['recovery_successful'] = False

        return recovery_result

    def _assess_system_health(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Assess overall system health."""
        health_assessment = {
            'overall_health': 'good',
            'component_health': {},
            'risk_factors': [],
            'recommendations': []
        }

        # Actor health
        actor_health = 'good'
        if simulation_state.actor_state.current_tension > simulation_state.actor_state.tension_threshold * 1.5:
            actor_health = 'critical'
        elif simulation_state.actor_state.current_tension > simulation_state.actor_state.tension_threshold:
            actor_health = 'warning'

        health_assessment['component_health']['actor'] = actor_health

        # Role health
        role_health_scores = []
        for role_state in simulation_state.role_states.values():
            role_score = role_state.stability_index
            if role_state.status.value == 'collapsed':
                role_score = 0.0
            role_health_scores.append(role_score)

        avg_role_health = np.mean(role_health_scores) if role_health_scores else 1.0
        role_health = 'good' if avg_role_health > 0.7 else 'warning' if avg_role_health > 0.4 else 'critical'
        health_assessment['component_health']['roles'] = role_health

        # Overall health
        health_scores = {'good': 3, 'warning': 2, 'critical': 1}
        component_scores = [health_scores[health] for health in health_assessment['component_health'].values()]
        avg_health_score = np.mean(component_scores)

        if avg_health_score > 2.5:
            health_assessment['overall_health'] = 'good'
        elif avg_health_score > 1.5:
            health_assessment['overall_health'] = 'warning'
        else:
            health_assessment['overall_health'] = 'critical'

        # Risk factors
        if actor_health == 'critical':
            health_assessment['risk_factors'].append('actor_overload')
        if role_health == 'critical':
            health_assessment['risk_factors'].append('role_instability')

        # Recommendations
        if health_assessment['overall_health'] == 'critical':
            health_assessment['recommendations'].append('immediate_intervention_required')
        elif health_assessment['overall_health'] == 'warning':
            health_assessment['recommendations'].append('monitor_closely')

        return health_assessment

    async def run_simulation_batch(self, simulation_configs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Run multiple simulations in batch mode.

        Args:
            simulation_configs: List of simulation configurations

        Returns:
            Batch execution results
        """
        batch_results = {
            'total_simulations': len(simulation_configs),
            'completed_simulations': 0,
            'failed_simulations': 0,
            'average_execution_time': 0.0,
            'results_summary': []
        }

        execution_times = []

        for config in simulation_configs:
            try:
                simulation_id = config['simulation_id']
                simulation_state = self._initialize_simulation_state(config)

                start_time = time.time()

                # Run simulation to completion
                while simulation_state.status not in ['completed', 'failed'] and simulation_state.current_step < simulation_state.max_steps:
                    timestep_result = await self.execute_timestep(simulation_state, simulation_state.dt)

                    if timestep_result['completion_status'] == 'failed':
                        break

                execution_time = time.time() - start_time
                execution_times.append(execution_time)

                result_summary = {
                    'simulation_id': simulation_id,
                    'status': simulation_state.status,
                    'final_step': simulation_state.current_step,
                    'execution_time': execution_time,
                    'final_tension': simulation_state.total_tension
                }

                batch_results['results_summary'].append(result_summary)

                if simulation_state.status == 'completed':
                    batch_results['completed_simulations'] += 1
                else:
                    batch_results['failed_simulations'] += 1

            except Exception as e:
                logger.error(f"Batch simulation failed: {e}")
                batch_results['failed_simulations'] += 1
                batch_results['results_summary'].append({
                    'simulation_id': config.get('simulation_id', 'unknown'),
                    'status': 'failed',
                    'error': str(e)
                })

        if execution_times:
            batch_results['average_execution_time'] = np.mean(execution_times)

        return batch_results

    def _initialize_simulation_state(self, config: Dict[str, Any]) -> SimulationState:
        """Initialize simulation state from configuration."""
        # This would create a proper SimulationState from config
        # Simplified implementation
        simulation_state = SimulationState(
            simulation_id=config['simulation_id'],
            name=config.get('name', 'Batch Simulation'),
            actor_state=ActorState(
                actor_id=config.get('actor_id', 1),
                name=config.get('actor_name', 'Default Actor')
            )
        )

        # Initialize other components based on config
        # This would be expanded in a full implementation

        return simulation_state

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        metrics = dict(self.performance_metrics)
        metrics.update(self.performance_monitor.get_metrics())
        return metrics

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
        self.performance_monitor.reset()


class PerformanceMonitor:
    """Monitor simulation performance and provide optimization recommendations."""

    def __init__(self):
        self.timestep_durations = defaultdict(list)
        self.engine_timings = defaultdict(lambda: defaultdict(list))
        self.optimization_suggestions = []

    def record_timestep_performance(self, simulation_id: str, duration: float, results: Dict[str, Any]):
        """Record performance data for a timestep."""
        self.timestep_durations[simulation_id].append(duration)

        # Record engine timings if available
        engine_results = results.get('engine_results', {})
        for engine_name, engine_result in engine_results.items():
            if isinstance(engine_result, dict) and 'execution_time' in engine_result:
                self.engine_timings[simulation_id][engine_name].append(engine_result['execution_time'])

        # Maintain history limit
        if len(self.timestep_durations[simulation_id]) > 100:
            self.timestep_durations[simulation_id] = self.timestep_durations[simulation_id][-50:]

    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        metrics = {
            'average_timestep_duration': 0.0,
            'engine_performance': {},
            'bottlenecks_identified': []
        }

        # Calculate average timestep duration across all simulations
        all_durations = []
        for durations in self.timestep_durations.values():
            all_durations.extend(durations)

        if all_durations:
            metrics['average_timestep_duration'] = np.mean(all_durations)

        # Engine performance analysis
        for simulation_id, engine_data in self.engine_timings.items():
            for engine_name, timings in engine_data.items():
                if timings:
                    avg_time = np.mean(timings)
                    if engine_name not in metrics['engine_performance']:
                        metrics['engine_performance'][engine_name] = []
                    metrics['engine_performance'][engine_name].append(avg_time)

        # Calculate average engine times
        for engine_name, times in metrics['engine_performance'].items():
            metrics['engine_performance'][engine_name] = np.mean(times)

        return metrics

    def reset(self):
        """Reset performance data."""
        self.timestep_durations.clear()
        self.engine_timings.clear()
        self.optimization_suggestions.clear()


class NumericalStabilityChecker:
    """Check and maintain numerical stability of simulations."""

    def __init__(self):
        self.stability_thresholds = {
            'tension_change_rate': 0.5,  # Maximum allowed tension change per timestep
            'activation_oscillation': 0.3,  # Maximum activation oscillation
            'coherence_drift': 0.2  # Maximum coherence drift
        }

    def assess_stability(self, simulation_state: SimulationState, timestep_results: Dict[str, Any]) -> Dict[str, Any]:
        """Assess numerical stability of the current state."""
        stability_assessment = {
            'overall_stability': 'stable',
            'stability_violations': [],
            'correction_applied': False,
            'stability_score': 1.0
        }

        violations = []

        # Check tension stability
        tension_change = abs(simulation_state.total_tension - getattr(simulation_state, '_previous_tension', simulation_state.total_tension))
        if tension_change > self.stability_thresholds['tension_change_rate']:
            violations.append('tension_instability')

        # Check activation stability
        for role_state in simulation_state.role_states.values():
            activation_history = getattr(role_state, 'activation_history', [])
            if len(activation_history) >= 3:
                recent_activations = [act for _, act in activation_history[-3:]]
                activation_std = np.std(recent_activations)
                if activation_std > self.stability_thresholds['activation_oscillation']:
                    violations.append(f'activation_oscillation_role_{role_state.role_id}')

        # Check coherence stability
        coherence_history = getattr(simulation_state.actor_state, 'coherence_history', [])
        if len(coherence_history) >= 3:
            recent_coherences = coherence_history[-3:]
            coherence_std = np.std(recent_coherences)
            if coherence_std > self.stability_thresholds['coherence_drift']:
                violations.append('coherence_drift')

        stability_assessment['stability_violations'] = violations
        stability_assessment['stability_score'] = max(0.0, 1.0 - len(violations) * 0.2)

        if violations:
            stability_assessment['overall_stability'] = 'unstable' if len(violations) <= 2 else 'critical'

        return stability_assessment
