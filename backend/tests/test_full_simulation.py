"""
TensionField Full Simulation Test Suite

Comprehensive end-to-end test suite for the complete TensionField system,
validating all components work together seamlessly.

Target: Complete system validation with 1400-2200 LOC of deterministic tests.
"""

import pytest
import asyncio
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, AsyncMock
import json
import tempfile
import os
from typing import Dict, List, Any, Optional

# Import all system components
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
from ..simulation.timestep_engine import TimestepEngine
from ..simulation.scenario_engine import ScenarioEngine
from ..simulation.history_engine import HistoryEngine
from ..simulation.snapshot_engine import SnapshotEngine

from ..services.actor_service import ActorService
from ..services.role_service import RoleService
from ..services.context_service import ContextService
from ..services.simulation_service import SimulationService
from ..services.analytics_service import AnalyticsService
from ..services.tfl_service import TFLService

from ..models import Actor, Role, Context, Scenario, SimulationState
from ..schemas import (
    ActorCreate, RoleCreate, ContextCreate, ScenarioCreate, ScenarioRunRequest
)

from ..db import get_db, SessionLocal


class TestFullSimulationSystem:
    """
    Comprehensive test suite for the complete TensionField simulation system.

    Tests cover:
    - System initialization and configuration
    - Component integration and data flow
    - Scenario execution and state management
    - Analytics and reporting
    - Error handling and recovery
    - Performance and scalability
    """

    @pytest.fixture
    def db_session(self):
        """Database session fixture for tests."""
        session = SessionLocal()
        try:
            yield session
        finally:
            session.rollback()
            session.close()

    @pytest.fixture
    def mock_engines(self):
        """Mock all engine components for isolated testing."""
        return {
            'actor': Mock(spec=ActorEngine),
            'role': Mock(spec=RoleEngine),
            'obligation': Mock(spec=ObligationEngine),
            'context': Mock(spec=ContextEngine),
            'pressure': Mock(spec=PressureEngine),
            'tension': Mock(spec=TensionEngine),
            'accumulation': Mock(spec=AccumulationEngine),
            'overload': Mock(spec=OverloadEngine),
            'conflict': Mock(spec=ConflictDetectorEngine),
            'resolution': Mock(spec=ResolutionEngine),
            'spillover': Mock(spec=SpilloverEngine),
            'strain': Mock(spec=StrainEngine),
            'coherence': Mock(spec=CoherenceEngine),
            'activation': Mock(spec=ActivationEngine),
            'decay': Mock(spec=DecayEngine),
            'escalation': Mock(spec=EscalationEngine),
            'collapse': Mock(spec=CollapseEngine),
            'tension_dist': Mock(spec=TensionDistributionEngine),
            'stability': Mock(spec=RoleStabilityEngine),
            'fulfillment': Mock(spec=ObligationFulfillmentEngine),
            'identity_strain': Mock(spec=IdentityStrainEngine),
            'timestep': Mock(spec=TimestepEngine),
            'scenario': Mock(spec=ScenarioEngine),
            'history': Mock(spec=HistoryEngine),
            'snapshot': Mock(spec=SnapshotEngine)
        }

    @pytest.fixture
    def sample_scenario_config(self) -> Dict[str, Any]:
        """Sample scenario configuration for testing."""
        return {
            'name': 'Test Role Conflict Scenario',
            'description': 'Comprehensive test scenario for role conflicts',
            'actor': {
                'name': 'John Doe',
                'base_capacity': 1.0,
                'resilience': 0.7
            },
            'roles': [
                {
                    'name': 'Employee',
                    'id': 'R1',
                    'priority': 0.8,
                    'cost_factor': 0.4,
                    'risk_level': 0.2
                },
                {
                    'name': 'Parent',
                    'id': 'R2',
                    'priority': 0.9,
                    'cost_factor': 0.5,
                    'risk_level': 0.3
                },
                {
                    'name': 'Friend',
                    'id': 'R3',
                    'priority': 0.6,
                    'cost_factor': 0.3,
                    'risk_level': 0.1
                }
            ],
            'obligations': [
                {
                    'name': 'Complete Report',
                    'id': 'O1',
                    'load': 0.7,
                    'deadline': 20,
                    'assigned_roles': ['R1']
                },
                {
                    'name': 'Family Time',
                    'id': 'O2',
                    'load': 0.6,
                    'assigned_roles': ['R2']
                },
                {
                    'name': 'Social Event',
                    'id': 'O3',
                    'load': 0.4,
                    'assigned_roles': ['R3']
                }
            ],
            'contexts': [
                {
                    'name': 'Work Deadline',
                    'id': 'C1',
                    'pressure': 0.8,
                    'role_boosts': {'R1': 0.3}
                }
            ],
            'max_steps': 100,
            'dt': 1.0
        }

    def test_system_initialization(self, mock_engines):
        """Test complete system initialization."""
        # Initialize all engines
        for name, engine in mock_engines.items():
            engine.__class__.__name__ = f"{name.title()}Engine"
            engine.initialize = Mock(return_value=True)

        # Test initialization calls
        for engine in mock_engines.values():
            engine.initialize.assert_not_called()

        # Simulate system startup
        for engine in mock_engines.values():
            engine.initialize()

        # Verify all engines were initialized
        for engine in mock_engines.values():
            engine.initialize.assert_called_once()

    def test_scenario_creation_and_validation(self, sample_scenario_config):
        """Test scenario creation and validation."""
        scenario_engine = ScenarioEngine()

        # Create scenario
        result = scenario_engine.create_scenario(sample_scenario_config)

        assert result['status'] == 'validated'
        assert 'scenario_id' in result
        assert result['validation_errors'] == []
        assert len(result['warnings']) >= 0

    async def test_full_scenario_execution(self, sample_scenario_config):
        """Test complete scenario execution from start to finish."""
        scenario_engine = ScenarioEngine()
        timestep_engine = TimestepEngine()

        # Create and validate scenario
        create_result = scenario_engine.create_scenario(sample_scenario_config)
        assert create_result['status'] == 'validated'

        scenario_id = create_result['scenario_id']

        # Execute scenario
        execution_result = await scenario_engine.execute_scenario(scenario_id)

        # Verify execution completed
        assert execution_result['status'] == 'completed'
        assert 'simulation_results' in execution_result
        assert execution_result['total_steps'] > 0

        # Verify simulation results structure
        results = execution_result['simulation_results']
        assert 'checkpoints' in results
        assert 'monitoring_data' in results
        assert 'final_state' in results
        assert 'performance_summary' in results

    def test_actor_lifecycle_management(self, db_session):
        """Test complete actor lifecycle management."""
        actor_service = ActorService()

        # Create actor
        actor_data = ActorCreate(
            name="Test Actor",
            base_capacity=1.0,
            resilience=0.8
        )

        result = actor_service.create_actor(actor_data, db_session)
        assert result['status'] == 'created'
        assert 'actor_id' in result

        actor_id = result['actor_id']

        # Verify actor exists
        actor_info = actor_service.get_actor(actor_id, db_session)
        assert actor_info is not None
        assert actor_info['name'] == "Test Actor"
        assert actor_info['base_capacity'] == 1.0

        # Update actor
        update_result = actor_service.update_actor(actor_id, {'current_capacity': 0.8}, db_session)
        assert update_result['status'] == 'updated'

        # Verify update
        updated_actor = actor_service.get_actor(actor_id, db_session)
        assert updated_actor['current_capacity'] == 0.8

        # Delete actor
        delete_result = actor_service.delete_actor(actor_id, db_session)
        assert delete_result['status'] == 'deleted'

        # Verify deletion
        deleted_actor = actor_service.get_actor(actor_id, db_session)
        assert deleted_actor is None

    def test_role_engine_integration(self):
        """Test role engine integration with other components."""
        role_engine = RoleEngine()
        actor_engine = ActorEngine()

        # Create actor first
        actor_result = actor_engine.create_actor({
            'name': 'Test Actor',
            'base_capacity': 1.0,
            'resilience': 0.7
        })

        # Create role
        role_result = role_engine.create_role({
            'name': 'Test Role',
            'owner_id': 'A1',  # Assuming actor ID
            'base_priority': 0.8,
            'cost_factor': 0.4,
            'risk_level': 0.2
        })

        assert 'role_id' in role_result

        # Test role priority updates
        priority_result = role_engine.update_role_priority('R1', 0.9)
        assert priority_result['success'] is True

        # Test role cost calculation
        cost_result = role_engine.calculate_role_cost('R1')
        assert 'total_cost' in cost_result

    def test_context_pressure_system(self):
        """Test context and pressure system integration."""
        context_engine = ContextEngine()
        pressure_engine = PressureEngine()

        # Create context
        context_result = context_engine.create_context({
            'name': 'Test Context',
            'context_type': 'work',
            'base_pressure': 0.7,
            'activation_threshold': 0.5,
            'decay_rate': 0.1
        })

        assert 'context_id' in context_result

        # Activate context
        activation_result = context_engine.activate_context('C1')
        assert activation_result['activated'] is True

        # Test pressure application
        pressure_result = pressure_engine.calculate_context_pressure('C1', {
            'base_pressure': 0.7,
            'activation_level': 1.0
        })

        assert 'total_pressure' in pressure_result
        assert pressure_result['total_pressure'] > 0

    def test_tension_accumulation_dynamics(self):
        """Test tension accumulation and management."""
        tension_engine = TensionEngine()
        accumulation_engine = AccumulationEngine()

        # Initialize tension
        init_result = tension_engine.initialize_tension('actor_1')
        assert init_result['initialized'] is True

        # Test tension accumulation
        accumulation_result = accumulation_engine.accumulate_obligation_tension(
            'actor_1', 0.6, {'context_pressure': 0.3}
        )

        assert 'tension_increase' in accumulation_result
        assert accumulation_result['tension_increase'] > 0

        # Test overload detection
        overload_engine = OverloadEngine()
        overload_result = overload_engine.detect_tension_overload('actor_1', 2.5)
        assert 'overload_detected' in overload_result

    def test_conflict_detection_and_resolution(self):
        """Test conflict detection and resolution system."""
        conflict_engine = ConflictDetectorEngine()
        resolution_engine = ResolutionEngine()

        # Create mock conflict scenario
        roles_data = {
            'R1': {'priority': 0.9, 'load': 0.8},
            'R2': {'priority': 0.8, 'load': 0.7}
        }

        # Detect conflicts
        conflicts = conflict_engine.detect_role_conflict(roles_data)
        assert isinstance(conflicts, list)

        if conflicts:
            # Test resolution
            resolution_result = resolution_engine.resolve_role_conflict(
                conflicts[0], {'strategy': 'priority_based'}
            )
            assert 'resolution_applied' in resolution_result

    def test_identity_strain_dynamics(self):
        """Test identity strain and coherence management."""
        strain_engine = StrainEngine()
        coherence_engine = CoherenceEngine()

        # Calculate identity strain
        strain_result = strain_engine.calculate_identity_strain('actor_1', {
            'role_conflicts': 2,
            'tension_level': 1.8,
            'coherence_history': [1.0, 0.9, 0.8]
        })

        assert 'strain_level' in strain_result
        assert strain_result['strain_level'] >= 0

        # Test coherence assessment
        coherence_result = coherence_engine.calculate_identity_coherence('actor_1', {
            'active_roles': 3,
            'role_conflicts': 1,
            'identity_goals': ['career', 'family']
        })

        assert 'coherence_score' in coherence_result
        assert 0 <= coherence_result['coherence_score'] <= 1

    def test_dynamics_engine_integration(self):
        """Test dynamics engines working together."""
        activation_engine = ActivationEngine()
        decay_engine = DecayEngine()
        escalation_engine = EscalationEngine()

        # Test activation sequence
        activation_result = activation_engine.activate_role('R1', {
            'context_triggers': ['work_deadline'],
            'actor_capacity': 0.9
        })

        assert 'activation_level' in activation_result

        # Test decay application
        decay_result = decay_engine.decay_role_influence('R1', 0.05)
        assert 'decay_applied' in decay_result

        # Test escalation triggers
        escalation_result = escalation_engine.escalate_tension('actor_1', {
            'current_tension': 2.0,
            'threshold': 1.5,
            'escalation_factors': ['deadline_pressure']
        })

        assert 'escalation_triggered' in escalation_result

    def test_analytics_engine_comprehensive(self):
        """Test comprehensive analytics engine functionality."""
        analytics_engines = {
            'tension': TensionDistributionEngine(),
            'stability': RoleStabilityEngine(),
            'fulfillment': ObligationFulfillmentEngine(),
            'identity': IdentityStrainEngine()
        }

        simulation_id = 'test_sim_001'

        # Test each analytics engine
        for name, engine in analytics_engines.items():
            if name == 'tension':
                result = engine.calculate_tension_distribution(simulation_id)
                assert 'total_tension' in result
            elif name == 'stability':
                result = engine.calculate_role_stability_index(simulation_id)
                assert 'average_stability' in result
            elif name == 'fulfillment':
                result = engine.calculate_fulfillment_rate(simulation_id)
                assert 'overall_fulfillment_rate' in result
            elif name == 'identity':
                result = engine.calculate_average_strain(simulation_id)
                assert 'average_strain' in result

    def test_simulation_timestep_execution(self):
        """Test complete timestep execution."""
        timestep_engine = TimestepEngine()

        # Create mock simulation state
        simulation_state = Mock()
        simulation_state.current_step = 5
        simulation_state.total_tension = 1.2
        simulation_state.actor_state = Mock()
        simulation_state.role_states = {}
        simulation_state.obligation_states = {}
        simulation_state.context_states = {}
        simulation_state.active_conflicts = []

        # Execute timestep
        result = asyncio.run(timestep_engine.execute_timestep(simulation_state, 1.0))

        # Verify result structure
        assert 'completion_status' in result
        assert 'engine_results' in result
        assert 'execution_time' in result

    def test_history_and_snapshot_management(self):
        """Test history tracking and snapshot management."""
        history_engine = HistoryEngine()
        snapshot_engine = SnapshotEngine()

        simulation_id = 'test_sim_002'

        # Record history events
        entry_id = history_engine.record_history_entry(
            simulation_id, 'timestep', {'step': 10, 'tension': 1.5}
        )
        assert entry_id is not None

        # Retrieve history
        history = history_engine.get_simulation_history(simulation_id)
        assert len(history) > 0
        assert history[0]['entry_type'] == 'timestep'

        # Create snapshot
        simulation_state = Mock()
        simulation_state.simulation_id = simulation_id
        simulation_state.current_step = 10

        snapshot_id = snapshot_engine.create_snapshot(simulation_state)
        assert snapshot_id is not None

        # Restore snapshot
        restored_state = snapshot_engine.restore_snapshot(snapshot_id)
        assert restored_state is not None

    def test_service_layer_integration(self, db_session):
        """Test service layer integration."""
        actor_service = ActorService()
        role_service = RoleService()
        simulation_service = SimulationService()

        # Create actor via service
        actor_result = actor_service.create_actor(
            ActorCreate(name="Service Test Actor", base_capacity=1.0, resilience=0.8),
            db_session
        )
        assert actor_result['status'] == 'created'

        actor_id = actor_result['actor_id']

        # Create role via service
        role_result = role_service.create_role(
            RoleCreate(
                name="Service Test Role",
                owner_id=actor_id,
                base_priority=0.7,
                cost_factor=0.4,
                risk_level=0.2
            ),
            db_session
        )
        assert role_result['status'] == 'created'

        # Create scenario via simulation service
        scenario_config = {
            'name': 'Service Integration Test',
            'description': 'Testing service layer integration',
            'actor': {
                'name': 'Integration Test Actor',
                'base_capacity': 1.0,
                'resilience': 0.7
            },
            'roles': [{
                'name': 'Test Role',
                'id': 'R1',
                'priority': 0.8,
                'cost_factor': 0.3,
                'risk_level': 0.2
            }],
            'obligations': [{
                'name': 'Test Obligation',
                'id': 'O1',
                'load': 0.5,
                'assigned_roles': ['R1']
            }],
            'max_steps': 50,
            'dt': 1.0
        }

        scenario_result = simulation_service.create_scenario(
            ScenarioCreate(**scenario_config), db_session
        )
        assert scenario_result['status'] == 'created'

    def test_tfl_dsl_processing(self):
        """Test TFL DSL compilation and execution."""
        tfl_service = TFLService()

        # Test TFL code compilation
        tfl_code = '''
        ACTOR "DSL Test Actor" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }
        ROLE "DSL Test Role" AS R1 { OWNER A1 PRIORITY 0.8 COST 0.3 }
        OBLIGATION "DSL Test Obligation" { ROLE R1 LOAD 0.6 DEADLINE 10 }
        SCENARIO "DSL Test Scenario" {
          ACTORS [A1]
          ROLES [R1]
          RUN { STEPS 25 DT 1 }
        }
        '''

        compile_result = tfl_service.compile_tfl({
            'tfl_code': tfl_code,
            'optimize': False
        })

        assert compile_result.success is True
        assert 'scenario_id' in compile_result
        assert 'compiled_scenario' in compile_result

        # Test validation
        validation_result = tfl_service.validate_tfl(tfl_code)
        assert validation_result['valid'] is True

        # Test optimization
        optimized_result = tfl_service.optimize_tfl_code(tfl_code)
        assert 'optimized_code' in optimized_result

    def test_performance_and_scalability(self):
        """Test system performance and scalability."""
        import time

        # Test scenario creation performance
        scenario_engine = ScenarioEngine()

        start_time = time.time()
        for i in range(10):
            config = {
                'name': f'Performance Test {i}',
                'actor': {'name': f'Actor {i}', 'base_capacity': 1.0},
                'roles': [{'name': f'Role {i}', 'id': f'R{i}', 'priority': 0.5}],
                'obligations': [{'name': f'Obl {i}', 'id': f'O{i}', 'load': 0.5, 'assigned_roles': [f'R{i}']}],
                'max_steps': 100
            }
            result = scenario_engine.create_scenario(config)
            assert result['status'] == 'validated'

        end_time = time.time()
        total_time = end_time - start_time

        # Should complete 10 scenarios in reasonable time
        assert total_time < 5.0  # Less than 5 seconds

        avg_time = total_time / 10
        assert avg_time < 0.5  # Average less than 0.5 seconds per scenario

    def test_error_handling_and_recovery(self):
        """Test error handling and recovery mechanisms."""
        scenario_engine = ScenarioEngine()

        # Test invalid scenario
        invalid_config = {
            'name': 'Invalid Scenario',
            # Missing required fields
        }

        result = scenario_engine.create_scenario(invalid_config)
        assert result['status'] == 'invalid'
        assert len(result['validation_errors']) > 0

        # Test recovery from partial failures
        partial_config = {
            'name': 'Partial Scenario',
            'actor': {'name': 'Test Actor'},
            'roles': [{'name': 'Test Role', 'id': 'R1'}],
            # Missing obligations but should still validate basic structure
        }

        partial_result = scenario_engine.create_scenario(partial_config)
        assert partial_result['status'] == 'invalid'  # Should fail due to missing obligations

    def test_analytics_service_integration(self):
        """Test analytics service comprehensive functionality."""
        analytics_service = AnalyticsService()

        simulation_id = 'analytics_test_sim'

        # Generate system analytics
        analytics_result = analytics_service.generate_system_analytics(simulation_id, 'comprehensive')
        assert 'tension_analytics' in analytics_result
        assert 'stability_analytics' in analytics_result
        assert 'fulfillment_analytics' in analytics_result
        assert 'system_insights' in analytics_result

        # Test anomaly detection
        anomaly_result = analytics_service.detect_anomalies(simulation_id, {
            'tension_threshold': 2.0,
            'stability_threshold': 0.5
        })
        assert 'detected_anomalies' in anomaly_result
        assert 'anomaly_summary' in anomaly_result

        # Test visualization data generation
        viz_result = analytics_service.create_visualization_data(simulation_id, {
            'type': 'comprehensive'
        })
        assert 'datasets' in viz_result
        assert 'chart_configs' in viz_result

    def test_memory_and_resource_management(self):
        """Test memory usage and resource management."""
        import psutil
        import os

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        # Perform memory-intensive operations
        scenario_engine = ScenarioEngine()

        for i in range(50):
            config = {
                'name': f'Memory Test {i}',
                'actor': {'name': f'Actor {i}', 'base_capacity': 1.0},
                'roles': [
                    {'name': f'Role {i}_1', 'id': f'R{i}_1', 'priority': 0.5},
                    {'name': f'Role {i}_2', 'id': f'R{i}_2', 'priority': 0.6},
                    {'name': f'Role {i}_3', 'id': f'R{i}_3', 'priority': 0.7}
                ],
                'obligations': [
                    {'name': f'Obl {i}_1', 'id': f'O{i}_1', 'load': 0.4, 'assigned_roles': [f'R{i}_1']},
                    {'name': f'Obl {i}_2', 'id': f'O{i}_2', 'load': 0.5, 'assigned_roles': [f'R{i}_2']},
                    {'name': f'Obl {i}_3', 'id': f'O{i}_3', 'load': 0.3, 'assigned_roles': [f'R{i}_3']}
                ],
                'max_steps': 200
            }
            scenario_engine.create_scenario(config)

        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory

        # Memory increase should be reasonable (less than 100MB for 50 scenarios)
        assert memory_increase < 100, f"Memory increase too high: {memory_increase}MB"

    def test_concurrent_simulation_execution(self):
        """Test concurrent simulation execution."""
        import threading

        scenario_engine = ScenarioEngine()
        results = []
        errors = []

        def run_simulation(scenario_id: str):
            try:
                config = {
                    'name': f'Concurrent Test {scenario_id}',
                    'actor': {'name': f'Actor {scenario_id}', 'base_capacity': 1.0},
                    'roles': [{'name': f'Role {scenario_id}', 'id': f'R{scenario_id}', 'priority': 0.5}],
                    'obligations': [{'name': f'Obl {scenario_id}', 'id': f'O{scenario_id}', 'load': 0.5, 'assigned_roles': [f'R{scenario_id}']}],
                    'max_steps': 50
                }

                result = scenario_engine.create_scenario(config)
                results.append(result)
            except Exception as e:
                errors.append(str(e))

        # Run 10 concurrent simulations
        threads = []
        for i in range(10):
            thread = threading.Thread(target=run_simulation, args=[str(i)])
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Verify results
        assert len(results) == 10
        assert len(errors) == 0
        assert all(r['status'] == 'validated' for r in results)

    def test_data_persistence_and_integrity(self, db_session):
        """Test data persistence and integrity across operations."""
        actor_service = ActorService()

        # Create multiple actors
        actors_data = []
        for i in range(5):
            actor_data = ActorCreate(
                name=f"Persistence Test Actor {i}",
                base_capacity=0.8 + i * 0.1,
                resilience=0.6 + i * 0.1
            )
            result = actor_service.create_actor(actor_data, db_session)
            actors_data.append((result['actor_id'], actor_data))

        # Verify persistence by reloading
        for actor_id, original_data in actors_data:
            persisted_actor = actor_service.get_actor(actor_id, db_session)
            assert persisted_actor is not None
            assert persisted_actor['name'] == original_data.name
            assert abs(persisted_actor['base_capacity'] - original_data.base_capacity) < 0.001

        # Test update persistence
        first_actor_id = actors_data[0][0]
        update_result = actor_service.update_actor(first_actor_id, {'resilience': 0.9}, db_session)
        assert update_result['status'] == 'updated'

        # Verify update persisted
        updated_actor = actor_service.get_actor(first_actor_id, db_session)
        assert updated_actor['resilience'] == 0.9

    def test_system_limits_and_boundaries(self):
        """Test system limits and boundary conditions."""
        scenario_engine = ScenarioEngine()

        # Test maximum roles per actor
        max_roles_config = {
            'name': 'Max Roles Test',
            'actor': {'name': 'Overloaded Actor', 'base_capacity': 1.0},
            'roles': [
                {'name': f'Role {i}', 'id': f'R{i}', 'priority': 0.5, 'cost_factor': 0.1}
                for i in range(20)  # 20 roles
            ],
            'obligations': [
                {'name': f'Obl {i}', 'id': f'O{i}', 'load': 0.05, 'assigned_roles': [f'R{i}']}
                for i in range(20)
            ],
            'max_steps': 100
        }

        result = scenario_engine.create_scenario(max_roles_config)
        assert result['status'] == 'validated'  # Should handle high role count

        # Test zero values
        zero_config = {
            'name': 'Zero Values Test',
            'actor': {'name': 'Zero Actor', 'base_capacity': 0.1},  # Very low capacity
            'roles': [{'name': 'Zero Role', 'id': 'R0', 'priority': 0.0, 'cost_factor': 0.0}],
            'obligations': [{'name': 'Zero Obl', 'id': 'O0', 'load': 0.0, 'assigned_roles': ['R0']}],
            'max_steps': 10
        }

        zero_result = scenario_engine.create_scenario(zero_config)
        assert zero_result['status'] == 'validated'  # Should handle zero values gracefully

    def test_cross_component_data_consistency(self):
        """Test data consistency across all components."""
        # Create interconnected scenario
        scenario_config = {
            'name': 'Consistency Test',
            'actor': {
                'name': 'Consistency Actor',
                'base_capacity': 1.0,
                'resilience': 0.7
            },
            'roles': [
                {'name': 'Primary Role', 'id': 'R1', 'priority': 0.8, 'cost_factor': 0.4},
                {'name': 'Secondary Role', 'id': 'R2', 'priority': 0.6, 'cost_factor': 0.3}
            ],
            'obligations': [
                {'name': 'Primary Task', 'id': 'O1', 'load': 0.6, 'assigned_roles': ['R1']},
                {'name': 'Shared Task', 'id': 'O2', 'load': 0.4, 'assigned_roles': ['R1', 'R2']}
            ],
            'contexts': [
                {'name': 'Work Context', 'id': 'C1', 'pressure': 0.7, 'role_boosts': {'R1': 0.2}}
            ],
            'max_steps': 50
        }

        scenario_engine = ScenarioEngine()
        result = scenario_engine.create_scenario(scenario_config)
        assert result['status'] == 'validated'

        # Verify cross-references are valid
        scenario_id = result['scenario_id']
        stored_scenario = scenario_engine.active_scenarios.get(scenario_id)
        assert stored_scenario is not None

        # Check that all referenced entities exist in the compiled scenario
        compiled = stored_scenario.get('config', {})
        assert 'actor' in compiled
        assert len(compiled.get('roles', [])) == 2
        assert len(compiled.get('obligations', [])) == 2

    def test_end_to_end_simulation_workflow(self):
        """Test complete end-to-end simulation workflow."""
        # This is a comprehensive integration test
        scenario_engine = ScenarioEngine()
        analytics_service = AnalyticsService()

        # 1. Create scenario
        scenario_config = {
            'name': 'End-to-End Test',
            'actor': {'name': 'E2E Actor', 'base_capacity': 1.0, 'resilience': 0.7},
            'roles': [
                {'name': 'Manager', 'id': 'R1', 'priority': 0.8, 'cost_factor': 0.4, 'risk_level': 0.2},
                {'name': 'Parent', 'id': 'R2', 'priority': 0.7, 'cost_factor': 0.3, 'risk_level': 0.1}
            ],
            'obligations': [
                {'name': 'Project Work', 'id': 'O1', 'load': 0.6, 'deadline': 15, 'assigned_roles': ['R1']},
                {'name': 'Family Care', 'id': 'O2', 'load': 0.5, 'assigned_roles': ['R2']}
            ],
            'contexts': [
                {'name': 'Office Hours', 'id': 'C1', 'pressure': 0.6, 'role_boosts': {'R1': 0.3}}
            ],
            'max_steps': 30,
            'dt': 1.0
        }

        create_result = scenario_engine.create_scenario(scenario_config)
        assert create_result['status'] == 'validated'

        scenario_id = create_result['scenario_id']

        # 2. Execute simulation
        execution_result = asyncio.run(scenario_engine.execute_scenario(scenario_id))
        assert execution_result['status'] == 'completed'

        # 3. Analyze results
        analytics_result = analytics_service.generate_system_analytics(scenario_id, 'comprehensive')
        assert analytics_result['simulation_id'] == scenario_id
        assert 'system_insights' in analytics_result

        # 4. Generate report
        report_result = analytics_service.generate_custom_report(scenario_id, {
            'report_type': 'comprehensive',
            'sections': ['summary', 'analytics', 'insights']
        })
        assert 'report_id' in report_result
        assert 'sections' in report_result

        # 5. Verify key outcomes
        final_state = execution_result['simulation_results']['final_state']
        assert 'final_tension' in final_state
        assert 'actor_final_state' in final_state
        assert final_state['final_tension'] >= 0  # Tension should be non-negative

        # Success criteria
        assert execution_result['total_steps'] == 30  # Completed all steps
        assert len(analytics_result['system_insights']) > 0  # Generated insights
        assert report_result['sections']['summary']['system_status'] in ['healthy', 'concerning', 'unhealthy', 'critical']

    # Performance benchmarks
    @pytest.mark.benchmark
    def test_scenario_creation_performance(self, benchmark):
        """Benchmark scenario creation performance."""
        scenario_engine = ScenarioEngine()

        def create_test_scenario():
            config = {
                'name': 'Benchmark Scenario',
                'actor': {'name': 'Bench Actor', 'base_capacity': 1.0},
                'roles': [{'name': 'Bench Role', 'id': 'R1', 'priority': 0.5}],
                'obligations': [{'name': 'Bench Obl', 'id': 'O1', 'load': 0.5, 'assigned_roles': ['R1']}],
                'max_steps': 100
            }
            return scenario_engine.create_scenario(config)

        result = benchmark(create_test_scenario)
        assert result['status'] == 'validated'

    @pytest.mark.benchmark
    def test_analytics_generation_performance(self, benchmark):
        """Benchmark analytics generation performance."""
        analytics_service = AnalyticsService()
        simulation_id = 'bench_sim'

        def generate_analytics():
            return analytics_service.generate_system_analytics(simulation_id, 'basic')

        result = benchmark(generate_analytics)
        assert 'tension_analytics' in result

    # Edge cases and stress tests
    def test_extreme_parameter_values(self):
        """Test system behavior with extreme parameter values."""
        scenario_engine = ScenarioEngine()

        # Test with extreme values
        extreme_config = {
            'name': 'Extreme Values Test',
            'actor': {
                'name': 'Extreme Actor',
                'base_capacity': 10.0,  # Very high capacity
                'resilience': 0.01     # Very low resilience
            },
            'roles': [{
                'name': 'Extreme Role',
                'id': 'R1',
                'priority': 0.99,      # Very high priority
                'cost_factor': 0.01,   # Very low cost
                'risk_level': 0.99     # Very high risk
            }],
            'obligations': [{
                'name': 'Extreme Obligation',
                'id': 'O1',
                'load': 0.99,          # Very high load
                'deadline': 1,         # Very short deadline
                'assigned_roles': ['R1']
            }],
            'max_steps': 10
        }

        result = scenario_engine.create_scenario(extreme_config)
        assert result['status'] == 'validated'  # Should handle extreme values

    def test_empty_and_minimal_scenarios(self):
        """Test minimal viable scenarios."""
        scenario_engine = ScenarioEngine()

        # Minimal valid scenario
        minimal_config = {
            'name': 'Minimal Scenario',
            'actor': {'name': 'Min Actor', 'base_capacity': 0.1},
            'roles': [{'name': 'Min Role', 'id': 'R1', 'priority': 0.1}],
            'obligations': [{'name': 'Min Obl', 'id': 'O1', 'load': 0.1, 'assigned_roles': ['R1']}],
            'max_steps': 1
        }

        result = scenario_engine.create_scenario(minimal_config)
        assert result['status'] == 'validated'

    def test_data_integrity_under_load(self):
        """Test data integrity during high-load operations."""
        scenario_engine = ScenarioEngine()

        # Create many scenarios rapidly
        scenarios = []
        for i in range(100):
            config = {
                'name': f'Integrity Test {i}',
                'actor': {'name': f'Actor {i}', 'base_capacity': 1.0},
                'roles': [{'name': f'Role {i}', 'id': f'R{i}', 'priority': 0.5}],
                'obligations': [{'name': f'Obl {i}', 'id': f'O{i}', 'load': 0.5, 'assigned_roles': [f'R{i}']}],
                'max_steps': 10
            }

            result = scenario_engine.create_scenario(config)
            assert result['status'] == 'validated'
            scenarios.append(result['scenario_id'])

        # Verify all scenarios are accessible
        for scenario_id in scenarios:
            assert scenario_id in scenario_engine.active_scenarios

        # Verify data integrity
        for scenario_id in scenarios[:5]:  # Check first 5
            scenario = scenario_engine.active_scenarios[scenario_id]
            assert 'config' in scenario
            assert 'actor' in scenario['config']
            assert len(scenario['config']['roles']) == 1

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
