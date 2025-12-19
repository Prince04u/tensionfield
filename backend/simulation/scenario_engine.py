"""
TensionField Scenario Engine

Advanced scenario management and execution engine for creating, running,
and analyzing complex tension field simulation scenarios.

Target: Comprehensive scenario management and execution.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import numpy as np
import logging
from datetime import datetime
from collections import defaultdict
import json
import uuid

from ..models import SimulationState, ActorState, RoleState, ObligationState, ContextState
from ..config import config
from .timestep_engine import TimestepEngine

logger = logging.getLogger(__name__)


class ScenarioEngine:
    """
    Comprehensive scenario management engine handling:

    - Scenario creation and configuration
    - Multi-scenario execution and comparison
    - Parameter sweep and optimization
    - Scenario validation and consistency checking
    - Results aggregation and statistical analysis
    """

    def __init__(self):
        self.scenario_templates = self._load_scenario_templates()
        self.active_scenarios = {}
        self.scenario_history = defaultdict(list)
        self.parameter_spaces = {}
        self.comparison_frameworks = {}

        self.timestep_engine = TimestepEngine()

        self.performance_metrics = {
            "scenarios_created": 0,
            "scenarios_executed": 0,
            "parameter_sweeps_completed": 0,
            "comparisons_performed": 0,
            "validations_completed": 0,
            "optimizations_run": 0
        }

    def create_scenario(self, scenario_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new simulation scenario from configuration.

        Args:
            scenario_config: Scenario configuration dictionary

        Returns:
            Created scenario information
        """
        self.performance_metrics["scenarios_created"] += 1

        scenario_id = str(uuid.uuid4())
        scenario = {
            'scenario_id': scenario_id,
            'name': scenario_config.get('name', f'Scenario_{scenario_id[:8]}'),
            'description': scenario_config.get('description', ''),
            'created_at': datetime.utcnow(),
            'status': 'created',
            'config': scenario_config,
            'execution_plan': self._generate_execution_plan(scenario_config),
            'validation_results': {},
            'execution_results': {}
        }

        # Validate scenario configuration
        validation_result = self.validate_scenario_config(scenario_config)
        scenario['validation_results'] = validation_result

        if validation_result['valid']:
            scenario['status'] = 'validated'
        else:
            scenario['status'] = 'invalid'

        self.active_scenarios[scenario_id] = scenario

        return {
            'scenario_id': scenario_id,
            'status': scenario['status'],
            'validation_errors': validation_result.get('errors', []),
            'warnings': validation_result.get('warnings', [])
        }

    def validate_scenario_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate scenario configuration for consistency and completeness.

        Args:
            config: Scenario configuration to validate

        Returns:
            Validation results
        """
        self.performance_metrics["validations_completed"] += 1

        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'checks_performed': []
        }

        # Required fields validation
        required_fields = ['actor', 'roles', 'obligations']
        for field in required_fields:
            if field not in config:
                validation_result['errors'].append(f"Missing required field: {field}")
                validation_result['valid'] = False
            validation_result['checks_performed'].append(f'field_presence_{field}')

        # Actor validation
        if 'actor' in config:
            actor_config = config['actor']
            if not isinstance(actor_config, dict):
                validation_result['errors'].append("Actor configuration must be a dictionary")
                validation_result['valid'] = False
            else:
                required_actor_fields = ['name', 'base_capacity']
                for field in required_actor_fields:
                    if field not in actor_config:
                        validation_result['errors'].append(f"Missing actor field: {field}")
                        validation_result['valid'] = False
            validation_result['checks_performed'].append('actor_config')

        # Roles validation
        if 'roles' in config:
            roles_config = config['roles']
            if not isinstance(roles_config, list):
                validation_result['errors'].append("Roles configuration must be a list")
                validation_result['valid'] = False
            else:
                for i, role_config in enumerate(roles_config):
                    if not isinstance(role_config, dict):
                        validation_result['errors'].append(f"Role {i} configuration must be a dictionary")
                        validation_result['valid'] = False
                    elif 'name' not in role_config:
                        validation_result['errors'].append(f"Role {i} missing 'name' field")
                        validation_result['valid'] = False
            validation_result['checks_performed'].append('roles_config')

        # Obligations validation
        if 'obligations' in config:
            obligations_config = config['obligations']
            if not isinstance(obligations_config, list):
                validation_result['errors'].append("Obligations configuration must be a list")
                validation_result['valid'] = False
            else:
                for i, obl_config in enumerate(obligations_config):
                    if not isinstance(obl_config, dict):
                        validation_result['errors'].append(f"Obligation {i} configuration must be a dictionary")
                        validation_result['valid'] = False
            validation_result['checks_performed'].append('obligations_config')

        # Cross-reference validation
        if validation_result['valid']:
            cross_validation = self._validate_cross_references(config)
            validation_result['errors'].extend(cross_validation.get('errors', []))
            validation_result['warnings'].extend(cross_validation.get('warnings', []))
            validation_result['checks_performed'].append('cross_references')

        return validation_result

    def _validate_cross_references(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate cross-references between scenario components."""
        validation = {'errors': [], 'warnings': []}

        # Get component IDs
        role_ids = set()
        if 'roles' in config:
            role_ids = {role.get('id', role.get('name', f'role_{i}'))
                       for i, role in enumerate(config['roles'])}

        obligation_ids = set()
        if 'obligations' in config:
            obligation_ids = {obl.get('id', obl.get('name', f'obligation_{i}'))
                            for i, obl in enumerate(config['obligations'])}

        # Check obligation role assignments
        if 'obligations' in config:
            for i, obl_config in enumerate(config['obligations']):
                assigned_roles = obl_config.get('assigned_roles', [])
                for role_ref in assigned_roles:
                    if role_ref not in role_ids:
                        validation['errors'].append(
                            f"Obligation {i} references unknown role: {role_ref}"
                        )

        # Check for orphaned roles (roles with no obligations - might be intentional)
        assigned_roles = set()
        if 'obligations' in config:
            for obl_config in config['obligations']:
                assigned_roles.update(obl_config.get('assigned_roles', []))

        unassigned_roles = role_ids - assigned_roles
        if unassigned_roles:
            validation['warnings'].append(
                f"Roles not assigned to any obligations: {list(unassigned_roles)}"
            )

        return validation

    def _generate_execution_plan(self, scenario_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate execution plan for the scenario."""
        execution_plan = {
            'simulation_steps': scenario_config.get('max_steps', 1000),
            'dt': scenario_config.get('dt', 1.0),
            'checkpoints': [],
            'termination_conditions': [],
            'monitoring_points': []
        }

        # Generate checkpoints
        max_steps = execution_plan['simulation_steps']
        checkpoint_interval = max(50, max_steps // 20)  # At least 20 checkpoints

        for step in range(0, max_steps + 1, checkpoint_interval):
            execution_plan['checkpoints'].append(step)

        # Define termination conditions
        execution_plan['termination_conditions'] = [
            {'condition': 'max_steps_reached', 'value': max_steps},
            {'condition': 'critical_tension', 'value': 5.0},
            {'condition': 'system_collapse', 'value': 0.8},  # 80% role collapse
            {'condition': 'all_obligations_complete', 'value': True}
        ]

        # Monitoring points
        monitoring_intervals = [10, 50, 100, 500]
        for interval in monitoring_intervals:
            if interval <= max_steps:
                execution_plan['monitoring_points'].append(interval)

        return execution_plan

    async def execute_scenario(self, scenario_id: str) -> Dict[str, Any]:
        """
        Execute a validated scenario.

        Args:
            scenario_id: ID of scenario to execute

        Returns:
            Execution results
        """
        if scenario_id not in self.active_scenarios:
            return {'error': 'Scenario not found'}

        scenario = self.active_scenarios[scenario_id]

        if scenario['status'] != 'validated':
            return {'error': 'Scenario not validated or invalid'}

        self.performance_metrics["scenarios_executed"] += 1

        execution_start = datetime.utcnow()
        execution_results = {
            'scenario_id': scenario_id,
            'execution_start': execution_start,
            'status': 'running',
            'simulation_results': {},
            'performance_metrics': {},
            'errors': []
        }

        try:
            # Initialize simulation state
            simulation_state = self._initialize_simulation_from_scenario(scenario['config'])

            # Execute simulation
            execution_plan = scenario['execution_plan']
            max_steps = execution_plan['simulation_steps']
            dt = execution_plan['dt']

            checkpoints = []
            monitoring_data = []

            for step in range(max_steps):
                # Execute timestep
                timestep_result = await self.timestep_engine.execute_timestep(simulation_state, dt)

                if timestep_result['completion_status'] == 'failed':
                    execution_results['errors'].append(f"Timestep {step} failed: {timestep_result.get('error', 'Unknown error')}")
                    execution_results['status'] = 'failed'
                    break

                # Record checkpoints
                if step in execution_plan['checkpoints']:
                    checkpoint_data = self._create_checkpoint_data(simulation_state, step)
                    checkpoints.append(checkpoint_data)

                # Record monitoring data
                if step in execution_plan['monitoring_points']:
                    monitoring_data.append({
                        'step': step,
                        'timestamp': datetime.utcnow(),
                        'metrics': self._extract_monitoring_metrics(simulation_state, timestep_result)
                    })

                # Check termination conditions
                if self._check_termination_conditions(simulation_state, execution_plan['termination_conditions']):
                    break

            # Finalize execution
            execution_results['execution_end'] = datetime.utcnow()
            execution_results['total_steps'] = simulation_state.current_step
            execution_results['final_status'] = simulation_state.status

            # Aggregate results
            execution_results['simulation_results'] = {
                'checkpoints': checkpoints,
                'monitoring_data': monitoring_data,
                'final_state': self._extract_final_state(simulation_state),
                'performance_summary': self._create_performance_summary(simulation_state, monitoring_data)
            }

            execution_results['performance_metrics'] = self.timestep_engine.get_performance_metrics()
            execution_results['status'] = 'completed'

            # Store execution results
            scenario['execution_results'] = execution_results
            scenario['status'] = 'completed'

        except Exception as e:
            logger.error(f"Scenario execution failed: {e}")
            execution_results['status'] = 'failed'
            execution_results['errors'].append(str(e))
            scenario['status'] = 'failed'

        return execution_results

    def _initialize_simulation_from_scenario(self, scenario_config: Dict[str, Any]) -> SimulationState:
        """Initialize simulation state from scenario configuration."""
        # Create actor
        actor_config = scenario_config['actor']
        actor_state = ActorState(
            actor_id=1,  # Simplified
            name=actor_config['name'],
            base_capacity=actor_config.get('base_capacity', 1.0),
            resilience=actor_config.get('resilience', 0.5)
        )

        # Create roles
        role_states = {}
        for role_config in scenario_config.get('roles', []):
            role_id = role_config.get('id', len(role_states) + 1)
            role_state = RoleState(
                role_id=role_id,
                name=role_config['name'],
                base_priority=role_config.get('priority', 0.5),
                cost_factor=role_config.get('cost_factor', 0.3),
                risk_level=role_config.get('risk_level', 0.2)
            )
            role_states[role_id] = role_state

        # Create obligations
        obligation_states = {}
        for obl_config in scenario_config.get('obligations', []):
            obl_id = obl_config.get('id', len(obligation_states) + 1)
            obligation_state = ObligationState(
                obligation_id=obl_id,
                name=obl_config['name'],
                base_load=obl_config.get('load', 0.5),
                deadline_steps=obl_config.get('deadline'),
                fulfillment_cost=obl_config.get('cost', 0.1),
                priority_boost=obl_config.get('priority_boost', 0.0)
            )

            # Assign roles
            assigned_roles = obl_config.get('assigned_roles', [])
            obligation_state.assigned_roles = set(assigned_roles)

            # Distribute load
            if assigned_roles:
                load_per_role = obligation_state.base_load / len(assigned_roles)
                obligation_state.load_distribution = {role_id: load_per_role for role_id in assigned_roles}

            obligation_states[obl_id] = obligation_state

        # Create contexts (optional)
        context_states = {}
        for ctx_config in scenario_config.get('contexts', []):
            ctx_id = ctx_config.get('id', len(context_states) + 1)
            # Context state initialization would go here
            pass

        # Create simulation state
        simulation_state = SimulationState(
            simulation_id=str(uuid.uuid4()),
            name=scenario_config.get('name', 'Scenario Simulation'),
            actor_state=actor_state
        )

        simulation_state.role_states = role_states
        simulation_state.obligation_states = obligation_states
        simulation_state.context_states = context_states
        simulation_state.max_steps = scenario_config.get('max_steps', 1000)
        simulation_state.dt = scenario_config.get('dt', 1.0)

        return simulation_state

    def _create_checkpoint_data(self, simulation_state: SimulationState, step: int) -> Dict[str, Any]:
        """Create checkpoint data for the current simulation state."""
        checkpoint = {
            'step': step,
            'timestamp': datetime.utcnow(),
            'actor_state': {
                'tension': simulation_state.actor_state.current_tension,
                'coherence': simulation_state.actor_state.identity_coherence,
                'capacity': simulation_state.actor_state.current_capacity
            },
            'role_states': {
                role_id: {
                    'activation': role.activation_level,
                    'load': role.current_load,
                    'stability': role.stability_index
                }
                for role_id, role in simulation_state.role_states.items()
            },
            'obligation_states': {
                obl_id: {
                    'completion': obl.completion_status,
                    'tension': obl.tension_generated,
                    'status': obl.lifecycle_stage.value
                }
                for obl_id, obl in simulation_state.obligation_states.items()
            },
            'system_metrics': {
                'total_tension': simulation_state.total_tension,
                'conflict_count': len(simulation_state.active_conflicts),
                'active_roles': len([r for r in simulation_state.role_states.values() if r.activation_level > 0.1])
            }
        }

        return checkpoint

    def _extract_monitoring_metrics(self, simulation_state: SimulationState,
                                   timestep_result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract monitoring metrics from simulation state and timestep results."""
        metrics = {
            'tension_level': simulation_state.total_tension,
            'actor_coherence': simulation_state.actor_state.identity_coherence,
            'active_conflicts': len(simulation_state.active_conflicts),
            'completed_obligations': len([obl for obl in simulation_state.obligation_states.values()
                                        if obl.lifecycle_stage.value == 'completed']),
            'timestep_duration': timestep_result.get('execution_time', 0.0)
        }

        # Add engine-specific metrics
        engine_results = timestep_result.get('engine_results', {})
        for engine_name, engine_result in engine_results.items():
            if isinstance(engine_result, dict):
                metrics[f'{engine_name}_status'] = 'completed' if not engine_result.get('errors') else 'failed'

        return metrics

    def _check_termination_conditions(self, simulation_state: SimulationState,
                                    termination_conditions: List[Dict[str, Any]]) -> bool:
        """Check if any termination conditions are met."""
        for condition in termination_conditions:
            condition_type = condition['condition']
            condition_value = condition['value']

            if condition_type == 'max_steps_reached':
                if simulation_state.current_step >= condition_value:
                    return True

            elif condition_type == 'critical_tension':
                if simulation_state.actor_state.current_tension >= condition_value:
                    return True

            elif condition_type == 'system_collapse':
                collapsed_roles = len([r for r in simulation_state.role_states.values()
                                     if r.status.value == 'collapsed'])
                total_roles = len(simulation_state.role_states)
                collapse_ratio = collapsed_roles / total_roles if total_roles > 0 else 0.0
                if collapse_ratio >= condition_value:
                    return True

            elif condition_type == 'all_obligations_complete':
                if condition_value:
                    all_complete = all(obl.lifecycle_stage.value == 'completed'
                                     for obl in simulation_state.obligation_states.values())
                    if all_complete:
                        return True

        return False

    def _extract_final_state(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Extract final state information from completed simulation."""
        final_state = {
            'total_steps': simulation_state.current_step,
            'final_tension': simulation_state.total_tension,
            'actor_final_state': {
                'tension': simulation_state.actor_state.current_tension,
                'coherence': simulation_state.actor_state.identity_coherence,
                'capacity': simulation_state.actor_state.current_capacity,
                'strain': simulation_state.actor_state.identity_strain
            },
            'role_final_states': {
                role_id: {
                    'activation': role.activation_level,
                    'load': role.current_load,
                    'stability': role.stability_index,
                    'status': role.status.value
                }
                for role_id, role in simulation_state.role_states.items()
            },
            'obligation_final_states': {
                obl_id: {
                    'completion': obl.completion_status,
                    'tension_generated': obl.tension_generated,
                    'status': obl.lifecycle_stage.value,
                    'success': obl.lifecycle_stage.value == 'completed'
                }
                for obl_id, obl in simulation_state.obligation_states.items()
            },
            'system_summary': {
                'total_conflicts': len(simulation_state.active_conflicts) + len(simulation_state.resolved_conflicts),
                'successful_obligations': len([obl for obl in simulation_state.obligation_states.values()
                                             if obl.lifecycle_stage.value == 'completed']),
                'failed_obligations': len([obl for obl in simulation_state.obligation_states.values()
                                          if obl.lifecycle_stage.value == 'failed'])
            }
        }

        return final_state

    def _create_performance_summary(self, simulation_state: SimulationState,
                                   monitoring_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create performance summary from monitoring data."""
        if not monitoring_data:
            return {'summary': 'No monitoring data available'}

        summary = {
            'total_execution_time': 0.0,
            'average_timestep_duration': 0.0,
            'tension_trajectory': [],
            'coherence_trajectory': [],
            'performance_trends': {}
        }

        # Calculate execution time
        if len(monitoring_data) >= 2:
            start_time = monitoring_data[0]['timestamp']
            end_time = monitoring_data[-1]['timestamp']
            summary['total_execution_time'] = (end_time - start_time).total_seconds()

        # Extract trajectories
        summary['tension_trajectory'] = [data['metrics']['tension_level'] for data in monitoring_data]
        summary['coherence_trajectory'] = [data['metrics']['actor_coherence'] for data in monitoring_data]

        # Calculate average timestep duration
        timestep_durations = [data['metrics']['timestep_duration'] for data in monitoring_data]
        summary['average_timestep_duration'] = np.mean(timestep_durations) if timestep_durations else 0.0

        # Performance trends
        if len(summary['tension_trajectory']) >= 3:
            tension_trend = np.polyfit(range(len(summary['tension_trajectory'])),
                                      summary['tension_trajectory'], 1)[0]
            summary['performance_trends']['tension_trend'] = float(tension_trend)

        return summary

    async def execute_parameter_sweep(self, base_scenario_config: Dict[str, Any],
                                      parameter_space: Dict[str, List[Any]]) -> Dict[str, Any]:
        """
        Execute parameter sweep across multiple scenarios.

        Args:
            base_scenario_config: Base scenario configuration
            parameter_space: Parameters to sweep over

        Returns:
            Parameter sweep results
        """
        self.performance_metrics["parameter_sweeps_completed"] += 1

        sweep_results = {
            'total_scenarios': 0,
            'completed_scenarios': 0,
            'failed_scenarios': 0,
            'parameter_combinations': [],
            'results_summary': {},
            'optimal_parameters': {},
            'sweep_duration': 0.0
        }

        sweep_start = datetime.utcnow()

        # Generate parameter combinations
        parameter_combinations = self._generate_parameter_combinations(parameter_space)
        sweep_results['parameter_combinations'] = parameter_combinations
        sweep_results['total_scenarios'] = len(parameter_combinations)

        # Execute scenarios
        results_summary = {}

        for i, params in enumerate(parameter_combinations):
            # Create scenario config with parameter combination
            scenario_config = base_scenario_config.copy()
            self._apply_parameters_to_config(scenario_config, params)

            # Create and execute scenario
            try:
                create_result = self.create_scenario(scenario_config)
                scenario_id = create_result['scenario_id']

                if create_result['status'] == 'validated':
                    execution_result = await self.execute_scenario(scenario_id)

                    if execution_result['status'] == 'completed':
                        sweep_results['completed_scenarios'] += 1

                        # Extract key metrics
                        final_state = execution_result['simulation_results']['final_state']
                        key_metrics = {
                            'final_tension': final_state['final_tension'],
                            'actor_coherence': final_state['actor_final_state']['coherence'],
                            'successful_obligations': final_state['system_summary']['successful_obligations'],
                            'total_conflicts': final_state['system_summary']['total_conflicts']
                        }

                        results_summary[f'combination_{i}'] = {
                            'parameters': params,
                            'metrics': key_metrics,
                            'execution_time': execution_result.get('total_steps', 0)
                        }
                    else:
                        sweep_results['failed_scenarios'] += 1
                else:
                    sweep_results['failed_scenarios'] += 1

            except Exception as e:
                logger.error(f"Parameter sweep scenario failed: {e}")
                sweep_results['failed_scenarios'] += 1

        sweep_results['results_summary'] = results_summary
        sweep_results['sweep_duration'] = (datetime.utcnow() - sweep_start).total_seconds()

        # Find optimal parameters
        if results_summary:
            sweep_results['optimal_parameters'] = self._find_optimal_parameters(results_summary)

        return sweep_results

    def _generate_parameter_combinations(self, parameter_space: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
        """Generate all combinations of parameters for sweep."""
        if not parameter_space:
            return [{}]

        # Simple implementation for small parameter spaces
        # In practice, would use itertools.product or similar
        combinations = []

        param_names = list(parameter_space.keys())
        param_values = [parameter_space[name] for name in param_names]

        # For simplicity, assume 2-3 parameters max
        if len(param_names) == 1:
            for val in param_values[0]:
                combinations.append({param_names[0]: val})
        elif len(param_names) == 2:
            for val1 in param_values[0]:
                for val2 in param_values[1]:
                    combinations.append({param_names[0]: val1, param_names[1]: val2})
        elif len(param_names) == 3:
            for val1 in param_values[0]:
                for val2 in param_values[1]:
                    for val3 in param_values[2]:
                        combinations.append({
                            param_names[0]: val1,
                            param_names[1]: val2,
                            param_names[2]: val3
                        })

        return combinations

    def _apply_parameters_to_config(self, config: Dict[str, Any], parameters: Dict[str, Any]):
        """Apply parameter values to scenario configuration."""
        # Apply parameters based on their paths
        for param_path, value in parameters.items():
            keys = param_path.split('.')
            target = config

            # Navigate to the parameter location
            for key in keys[:-1]:
                if key not in target:
                    target[key] = {}
                target = target[key]

            # Set the value
            target[keys[-1]] = value

    def _find_optimal_parameters(self, results_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Find optimal parameter combination based on results."""
        if not results_summary:
            return {}

        # Simple optimization: minimize final tension, maximize coherence and successful obligations
        best_score = -float('inf')
        optimal_params = {}
        optimal_metrics = {}

        for combination_key, result in results_summary.items():
            metrics = result['metrics']
            parameters = result['parameters']

            # Calculate composite score
            score = (
                -metrics['final_tension'] * 0.4 +  # Minimize tension
                metrics['actor_coherence'] * 0.3 +  # Maximize coherence
                metrics['successful_obligations'] * 0.3  # Maximize success
            )

            if score > best_score:
                best_score = score
                optimal_params = parameters
                optimal_metrics = metrics

        return {
            'parameters': optimal_params,
            'score': best_score,
            'metrics': optimal_metrics
        }

    def compare_scenarios(self, scenario_ids: List[str], comparison_criteria: List[str] = None) -> Dict[str, Any]:
        """
        Compare multiple executed scenarios.

        Args:
            scenario_ids: IDs of scenarios to compare
            comparison_criteria: Criteria for comparison

        Returns:
            Scenario comparison results
        """
        self.performance_metrics["comparisons_performed"] += 1

        if comparison_criteria is None:
            comparison_criteria = ['tension_levels', 'obligation_success', 'actor_coherence', 'execution_time']

        comparison_results = {
            'scenarios_compared': len(scenario_ids),
            'comparison_criteria': comparison_criteria,
            'scenario_results': {},
            'statistical_comparison': {},
            'ranking': [],
            'insights': []
        }

        # Collect results from executed scenarios
        valid_scenarios = []
        for scenario_id in scenario_ids:
            if scenario_id in self.active_scenarios:
                scenario = self.active_scenarios[scenario_id]
                if scenario.get('status') == 'completed' and 'execution_results' in scenario:
                    valid_scenarios.append(scenario)

        if not valid_scenarios:
            return {'error': 'No valid completed scenarios found'}

        # Extract comparison data
        for scenario in valid_scenarios:
            scenario_data = {
                'scenario_id': scenario['scenario_id'],
                'name': scenario['name'],
                'metrics': {}
            }

            execution_results = scenario['execution_results']
            final_state = execution_results['simulation_results']['final_state']

            # Extract comparison metrics
            if 'tension_levels' in comparison_criteria:
                scenario_data['metrics']['final_tension'] = final_state['final_tension']
                scenario_data['metrics']['tension_trajectory'] = execution_results['simulation_results'].get('checkpoints', [])

            if 'obligation_success' in comparison_criteria:
                scenario_data['metrics']['successful_obligations'] = final_state['system_summary']['successful_obligations']
                scenario_data['metrics']['total_obligations'] = len(final_state['obligation_final_states'])

            if 'actor_coherence' in comparison_criteria:
                scenario_data['metrics']['final_coherence'] = final_state['actor_final_state']['coherence']

            if 'execution_time' in comparison_criteria:
                scenario_data['metrics']['execution_time'] = execution_results.get('total_steps', 0)

            comparison_results['scenario_results'][scenario['scenario_id']] = scenario_data

        # Perform statistical comparison
        comparison_results['statistical_comparison'] = self._perform_statistical_comparison(
            comparison_results['scenario_results'], comparison_criteria
        )

        # Rank scenarios
        comparison_results['ranking'] = self._rank_scenarios(
            comparison_results['scenario_results'], comparison_criteria
        )

        # Generate insights
        comparison_results['insights'] = self._generate_comparison_insights(
            comparison_results['scenario_results'], comparison_results['ranking']
        )

        return comparison_results

    def _perform_statistical_comparison(self, scenario_results: Dict[str, Any],
                                       comparison_criteria: List[str]) -> Dict[str, Any]:
        """Perform statistical comparison of scenario results."""
        statistical_comparison = {}

        for criterion in comparison_criteria:
            values = []
            for scenario_data in scenario_results.values():
                if criterion in scenario_data['metrics']:
                    if criterion == 'tension_levels':
                        values.append(scenario_data['metrics']['final_tension'])
                    else:
                        values.append(scenario_data['metrics'][criterion])

            if len(values) >= 2:
                statistical_comparison[criterion] = {
                    'mean': float(np.mean(values)),
                    'std_dev': float(np.std(values)),
                    'min': float(np.min(values)),
                    'max': float(np.max(values)),
                    'range': float(np.max(values) - np.min(values))
                }

        return statistical_comparison

    def _rank_scenarios(self, scenario_results: Dict[str, Any],
                       comparison_criteria: List[str]) -> List[Dict[str, Any]]:
        """Rank scenarios based on comparison criteria."""
        rankings = []

        for scenario_data in scenario_results.values():
            score = 0.0
            metrics = scenario_data['metrics']

            # Scoring based on criteria (higher score = better)
            for criterion in comparison_criteria:
                if criterion in metrics:
                    value = metrics[criterion]

                    if criterion == 'tension_levels':
                        score -= value  # Lower tension = better
                    elif criterion in ['obligation_success', 'successful_obligations', 'final_coherence']:
                        score += value  # Higher values = better
                    elif criterion == 'execution_time':
                        score -= value * 0.1  # Slight penalty for longer execution

            rankings.append({
                'scenario_id': scenario_data['scenario_id'],
                'name': scenario_data['name'],
                'score': score,
                'rank': 0  # Will be set after sorting
            })

        # Sort by score and assign ranks
        rankings.sort(key=lambda x: x['score'], reverse=True)
        for i, ranking in enumerate(rankings):
            ranking['rank'] = i + 1

        return rankings

    def _generate_comparison_insights(self, scenario_results: Dict[str, Any],
                                    rankings: List[Dict[str, Any]]) -> List[str]:
        """Generate insights from scenario comparison."""
        insights = []

        if not rankings:
            return insights

        # Best performing scenario
        best_scenario = rankings[0]
        insights.append(f"Best performing scenario: {best_scenario['name']} (Score: {best_scenario['score']:.2f})")

        # Performance spread
        scores = [r['score'] for r in rankings]
        score_range = max(scores) - min(scores)
        if score_range > 1.0:
            insights.append(f"Significant performance variation across scenarios (range: {score_range:.2f})")
        else:
            insights.append("Scenarios show similar performance levels")

        # Common patterns
        high_performers = [r for r in rankings if r['rank'] <= len(rankings) // 3]
        if high_performers:
            insights.append(f"Top {len(high_performers)} scenarios share common characteristics worth investigating")

        return insights

    def _load_scenario_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load predefined scenario templates."""
        # In practice, this would load from files or database
        templates = {
            'basic_role_conflict': {
                'name': 'Basic Role Conflict',
                'description': 'Simple scenario with conflicting roles',
                'config': {
                    'actor': {'name': 'TestActor', 'base_capacity': 1.0},
                    'roles': [
                        {'name': 'Employee', 'priority': 0.7, 'cost_factor': 0.4},
                        {'name': 'Parent', 'priority': 0.8, 'cost_factor': 0.5}
                    ],
                    'obligations': [
                        {'name': 'WorkTask', 'load': 0.6, 'assigned_roles': ['Employee']},
                        {'name': 'FamilyTask', 'load': 0.5, 'assigned_roles': ['Parent']}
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
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0
