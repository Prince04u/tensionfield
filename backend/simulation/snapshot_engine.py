"""
TensionField Snapshot Engine

Advanced simulation state snapshot management and restoration engine.

Target: Efficient state capture, storage, restoration, and analysis.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union, Iterator
import numpy as np
import logging
from datetime import datetime, timedelta
from collections import defaultdict, deque
import json
import hashlib
import uuid
import pickle
import copy

from ..db import SimulationSnapshot
from ..models import SimulationState
from ..config import config

logger = logging.getLogger(__name__)


class SnapshotEngine:
    """
    Comprehensive simulation snapshot management engine handling:

    - Snapshot creation and storage
    - State restoration and branching
    - Snapshot comparison and diffing
    - Incremental snapshots and compression
    - Snapshot versioning and metadata
    - Performance optimization for large simulations
    """

    def __init__(self):
        self.snapshots = {}  # snapshot_id -> snapshot data
        self.simulation_snapshots = defaultdict(list)  # simulation_id -> list of snapshot_ids
        self.snapshot_metadata = {}  # snapshot_id -> metadata
        self.incremental_base = {}  # snapshot_id -> base_snapshot_id for incremental snapshots
        self.compression_cache = {}  # cache for compressed snapshots

        # Configuration
        self.max_snapshots_per_simulation = config.get('MAX_SNAPSHOTS_PER_SIMULATION', 100)
        self.compression_enabled = config.get('SNAPSHOT_COMPRESSION', True)
        self.compression_level = config.get('SNAPSHOT_COMPRESSION_LEVEL', 6)
        self.auto_cleanup_enabled = config.get('AUTO_CLEANUP_SNAPSHOTS', True)
        self.cleanup_retention_days = config.get('SNAPSHOT_RETENTION_DAYS', 7)

        self.performance_metrics = {
            "snapshots_created": 0,
            "snapshots_restored": 0,
            "snapshots_compared": 0,
            "incremental_snapshots": 0,
            "compression_operations": 0,
            "storage_operations": 0,
            "cleanup_operations": 0
        }

    def create_snapshot(self, simulation_state: SimulationState, snapshot_type: str = 'full',
                       metadata: Optional[Dict[str, Any]] = None,
                       incremental: bool = False) -> str:
        """
        Create a snapshot of the current simulation state.

        Args:
            simulation_state: Current simulation state
            snapshot_type: Type of snapshot (full, incremental, minimal)
            metadata: Additional metadata for the snapshot
            incremental: Whether to create an incremental snapshot

        Returns:
            Snapshot ID
        """
        self.performance_metrics["snapshots_created"] += 1

        snapshot_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()

        # Prepare snapshot data based on type
        if snapshot_type == 'minimal':
            snapshot_data = self._create_minimal_snapshot(simulation_state)
        elif snapshot_type == 'incremental' and incremental:
            snapshot_data = self._create_incremental_snapshot(simulation_state)
            self.performance_metrics["incremental_snapshots"] += 1
        else:
            snapshot_data = self._create_full_snapshot(simulation_state)

        # Generate metadata
        snapshot_metadata = {
            'snapshot_id': snapshot_id,
            'simulation_id': simulation_state.simulation_id,
            'created_at': timestamp,
            'step': simulation_state.current_step,
            'snapshot_type': snapshot_type,
            'incremental': incremental,
            'data_size': len(json.dumps(snapshot_data, default=str)),
            'data_hash': hashlib.md5(json.dumps(snapshot_data, sort_keys=True, default=str).encode()).hexdigest(),
            'compression_applied': False
        }

        # Add custom metadata
        if metadata:
            snapshot_metadata.update(metadata)

        # Add performance metrics
        snapshot_metadata['performance_metrics'] = {
            'total_tension': simulation_state.total_tension,
            'active_roles': len([r for r in simulation_state.role_states.values() if r.activation_level > 0.1]),
            'pending_obligations': len([o for o in simulation_state.obligation_states.values()
                                      if o.lifecycle_stage.value == 'active']),
            'active_conflicts': len(simulation_state.active_conflicts)
        }

        # Compress if enabled and beneficial
        if self.compression_enabled and snapshot_metadata['data_size'] > 1024:  # 1KB threshold
            compressed_data = self._compress_snapshot(snapshot_data)
            if len(compressed_data) < snapshot_metadata['data_size']:
                snapshot_data = compressed_data
                snapshot_metadata['compression_applied'] = True
                snapshot_metadata['compressed_size'] = len(compressed_data)
                self.performance_metrics["compression_operations"] += 1

        # Store snapshot
        self.snapshots[snapshot_id] = snapshot_data
        self.snapshot_metadata[snapshot_id] = snapshot_metadata
        self.simulation_snapshots[simulation_state.simulation_id].append(snapshot_id)

        # Maintain snapshot limits
        self._maintain_snapshot_limits(simulation_state.simulation_id)

        logger.info(f"Created snapshot {snapshot_id} for simulation {simulation_state.simulation_id} at step {simulation_state.current_step}")

        return snapshot_id

    def _create_full_snapshot(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Create a full snapshot of the simulation state."""
        snapshot = {
            'simulation_id': simulation_state.simulation_id,
            'current_step': simulation_state.current_step,
            'total_tension': simulation_state.total_tension,
            'dt': simulation_state.dt,
            'status': simulation_state.status,
            'actor_state': self._serialize_actor_state(simulation_state.actor_state),
            'role_states': {rid: self._serialize_role_state(rstate)
                          for rid, rstate in simulation_state.role_states.items()},
            'obligation_states': {oid: self._serialize_obligation_state(ostate)
                                for oid, ostate in simulation_state.obligation_states.items()},
            'context_states': {cid: self._serialize_context_state(cstate)
                             for cid, cstate in simulation_state.context_states.items()},
            'active_conflicts': [self._serialize_conflict(conflict)
                               for conflict in simulation_state.active_conflicts],
            'resolved_conflicts': [self._serialize_conflict(conflict)
                                 for conflict in simulation_state.resolved_conflicts],
            'system_metrics': {
                'total_system_load': simulation_state.total_system_load,
                'average_role_activation': np.mean([r.activation_level for r in simulation_state.role_states.values()]),
                'obligation_completion_rate': len([o for o in simulation_state.obligation_states.values()
                                                 if o.lifecycle_stage.value == 'completed']) / max(len(simulation_state.obligation_states), 1),
                'conflict_resolution_rate': len(simulation_state.resolved_conflicts) / max(len(simulation_state.active_conflicts) + len(simulation_state.resolved_conflicts), 1)
            }
        }

        return snapshot

    def _create_minimal_snapshot(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Create a minimal snapshot with essential state information."""
        return {
            'simulation_id': simulation_state.simulation_id,
            'current_step': simulation_state.current_step,
            'total_tension': simulation_state.total_tension,
            'actor_tension': simulation_state.actor_state.current_tension,
            'actor_coherence': simulation_state.actor_state.identity_coherence,
            'active_roles': len([r for r in simulation_state.role_states.values() if r.activation_level > 0.1]),
            'pending_obligations': len([o for o in simulation_state.obligation_states.values()
                                      if o.lifecycle_stage.value == 'active']),
            'active_conflicts': len(simulation_state.active_conflicts),
            'status': simulation_state.status
        }

    def _create_incremental_snapshot(self, simulation_state: SimulationState) -> Dict[str, Any]:
        """Create an incremental snapshot based on the most recent full snapshot."""
        # Find the most recent full snapshot for this simulation
        simulation_snapshots = self.simulation_snapshots[simulation_state.simulation_id]
        base_snapshot_id = None

        for snap_id in reversed(simulation_snapshots):
            meta = self.snapshot_metadata[snap_id]
            if meta['snapshot_type'] == 'full' and not meta.get('incremental', False):
                base_snapshot_id = snap_id
                break

        if base_snapshot_id is None:
            # No base snapshot found, create full snapshot instead
            return self._create_full_snapshot(simulation_state)

        # Get base snapshot data
        base_snapshot = self.snapshots[base_snapshot_id]
        if self.snapshot_metadata[base_snapshot_id].get('compression_applied'):
            base_snapshot = self._decompress_snapshot(base_snapshot)

        # Create incremental data
        incremental_data = {
            'base_snapshot_id': base_snapshot_id,
            'changes': self._calculate_incremental_changes(base_snapshot, simulation_state)
        }

        # Store incremental relationship
        self.incremental_base[simulation_state.simulation_id] = base_snapshot_id

        return incremental_data

    def _calculate_incremental_changes(self, base_snapshot: Dict[str, Any],
                                     current_state: SimulationState) -> Dict[str, Any]:
        """Calculate changes between base snapshot and current state."""
        changes = {}

        # Compare key metrics
        if base_snapshot['total_tension'] != current_state.total_tension:
            changes['total_tension'] = current_state.total_tension

        if base_snapshot['current_step'] != current_state.current_step:
            changes['current_step'] = current_state.current_step

        # Compare actor state
        base_actor = base_snapshot['actor_state']
        current_actor = self._serialize_actor_state(current_state.actor_state)
        actor_changes = self._calculate_dict_changes(base_actor, current_actor)
        if actor_changes:
            changes['actor_state'] = actor_changes

        # Compare role states
        role_changes = {}
        for role_id, current_role_state in current_state.role_states.items():
            base_role = base_snapshot.get('role_states', {}).get(role_id)
            if base_role:
                current_serialized = self._serialize_role_state(current_role_state)
                role_diff = self._calculate_dict_changes(base_role, current_serialized)
                if role_diff:
                    role_changes[role_id] = role_diff
            else:
                # New role
                role_changes[role_id] = {'new': True, 'data': self._serialize_role_state(current_role_state)}

        if role_changes:
            changes['role_states'] = role_changes

        # Compare obligation states
        obligation_changes = {}
        for obl_id, current_obl_state in current_state.obligation_states.items():
            base_obl = base_snapshot.get('obligation_states', {}).get(obl_id)
            if base_obl:
                current_serialized = self._serialize_obligation_state(current_obl_state)
                obl_diff = self._calculate_dict_changes(base_obl, current_serialized)
                if obl_diff:
                    obligation_changes[obl_id] = obl_diff

        if obligation_changes:
            changes['obligation_states'] = obligation_changes

        return changes

    def _calculate_dict_changes(self, base_dict: Dict[str, Any], current_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate changes between two dictionaries."""
        changes = {}

        # Check for modified values
        for key, current_value in current_dict.items():
            if key not in base_dict or base_dict[key] != current_value:
                changes[key] = current_value

        # Check for removed keys (though this is rare in our use case)
        for key in base_dict:
            if key not in current_dict:
                changes[key] = None  # Mark as removed

        return changes

    def _serialize_actor_state(self, actor_state) -> Dict[str, Any]:
        """Serialize actor state to dictionary."""
        return {
            'actor_id': actor_state.actor_id,
            'name': actor_state.name,
            'base_capacity': actor_state.base_capacity,
            'current_capacity': actor_state.current_capacity,
            'resilience': actor_state.resilience,
            'current_tension': actor_state.current_tension,
            'identity_coherence': actor_state.identity_coherence,
            'identity_strain': actor_state.identity_strain,
            'status': actor_state.status.value if hasattr(actor_state.status, 'value') else str(actor_state.status)
        }

    def _serialize_role_state(self, role_state) -> Dict[str, Any]:
        """Serialize role state to dictionary."""
        return {
            'role_id': role_state.role_id,
            'name': role_state.name,
            'base_priority': role_state.base_priority,
            'current_priority': role_state.current_priority,
            'cost_factor': role_state.cost_factor,
            'activation_level': role_state.activation_level,
            'current_load': role_state.current_load,
            'stability_index': role_state.stability_index,
            'status': role_state.status.value if hasattr(role_state.status, 'value') else str(role_state.status)
        }

    def _serialize_obligation_state(self, obligation_state) -> Dict[str, Any]:
        """Serialize obligation state to dictionary."""
        return {
            'obligation_id': obligation_state.obligation_id,
            'name': obligation_state.name,
            'base_load': obligation_state.base_load,
            'completion_status': obligation_state.completion_status,
            'tension_generated': obligation_state.tension_generated,
            'lifecycle_stage': obligation_state.lifecycle_stage.value if hasattr(obligation_state.lifecycle_stage, 'value') else str(obligation_state.lifecycle_stage)
        }

    def _serialize_context_state(self, context_state) -> Dict[str, Any]:
        """Serialize context state to dictionary."""
        return {
            'context_id': getattr(context_state, 'context_id', 'unknown'),
            'name': getattr(context_state, 'name', 'unknown'),
            'pressure_level': getattr(context_state, 'pressure_level', 0.0),
            'activation_level': getattr(context_state, 'activation_level', 0.0),
            'status': getattr(context_state, 'status', 'unknown')
        }

    def _serialize_conflict(self, conflict) -> Dict[str, Any]:
        """Serialize conflict to dictionary."""
        return {
            'conflict_id': getattr(conflict, 'conflict_id', str(uuid.uuid4())),
            'type': getattr(conflict, 'conflict_type', 'unknown'),
            'severity': getattr(conflict, 'severity', 0.0),
            'involved_entities': getattr(conflict, 'involved_entities', []),
            'status': getattr(conflict, 'status', 'unknown'),
            'resolution_strategy': getattr(conflict, 'resolution_strategy', None)
        }

    def restore_snapshot(self, snapshot_id: str, target_simulation_state: Optional[SimulationState] = None) -> SimulationState:
        """
        Restore simulation state from a snapshot.

        Args:
            snapshot_id: ID of snapshot to restore
            target_simulation_state: Optional existing state to update

        Returns:
            Restored simulation state
        """
        self.performance_metrics["snapshots_restored"] += 1

        if snapshot_id not in self.snapshots:
            raise ValueError(f"Snapshot {snapshot_id} not found")

        snapshot_data = self.snapshots[snapshot_id]
        metadata = self.snapshot_metadata[snapshot_id]

        # Decompress if necessary
        if metadata.get('compression_applied'):
            snapshot_data = self._decompress_snapshot(snapshot_data)

        # Handle incremental snapshots
        if metadata.get('incremental') and 'base_snapshot_id' in snapshot_data:
            snapshot_data = self._restore_incremental_snapshot(snapshot_data)

        # Create or update simulation state
        if target_simulation_state is None:
            simulation_state = SimulationState(
                simulation_id=metadata['simulation_id'],
                name=f"Restored from {snapshot_id}",
                actor_state=None  # Will be set below
            )
        else:
            simulation_state = target_simulation_state

        # Restore state from snapshot data
        simulation_state.simulation_id = snapshot_data['simulation_id']
        simulation_state.current_step = snapshot_data['current_step']
        simulation_state.total_tension = snapshot_data['total_tension']
        simulation_state.dt = snapshot_data.get('dt', 1.0)
        simulation_state.status = snapshot_data.get('status', 'restored')

        # Restore actor state
        if 'actor_state' in snapshot_data:
            simulation_state.actor_state = self._deserialize_actor_state(snapshot_data['actor_state'])

        # Restore role states
        if 'role_states' in snapshot_data:
            simulation_state.role_states = {
                rid: self._deserialize_role_state(rdata)
                for rid, rdata in snapshot_data['role_states'].items()
            }

        # Restore obligation states
        if 'obligation_states' in snapshot_data:
            simulation_state.obligation_states = {
                oid: self._deserialize_obligation_state(odata)
                for oid, odata in snapshot_data['obligation_states'].items()
            }

        # Restore context states
        if 'context_states' in snapshot_data:
            simulation_state.context_states = {
                cid: self._deserialize_context_state(cdata)
                for cid, cdata in snapshot_data['context_states'].items()
            }

        # Restore conflicts
        if 'active_conflicts' in snapshot_data:
            simulation_state.active_conflicts = [
                self._deserialize_conflict(cdata) for cdata in snapshot_data['active_conflicts']
            ]

        if 'resolved_conflicts' in snapshot_data:
            simulation_state.resolved_conflicts = [
                self._deserialize_conflict(cdata) for cdata in snapshot_data['resolved_conflicts']
            ]

        logger.info(f"Restored simulation state from snapshot {snapshot_id}")

        return simulation_state

    def _restore_incremental_snapshot(self, incremental_data: Dict[str, Any]) -> Dict[str, Any]:
        """Restore a full snapshot from incremental data."""
        base_snapshot_id = incremental_data['base_snapshot_id']
        base_snapshot = self.snapshots[base_snapshot_id]

        # Decompress base if necessary
        base_metadata = self.snapshot_metadata[base_snapshot_id]
        if base_metadata.get('compression_applied'):
            base_snapshot = self._decompress_snapshot(base_snapshot)

        # Apply changes to create full snapshot
        full_snapshot = copy.deepcopy(base_snapshot)

        changes = incremental_data['changes']
        for key, value in changes.items():
            if key in ['role_states', 'obligation_states']:
                # Handle nested changes
                if key not in full_snapshot:
                    full_snapshot[key] = {}
                for sub_key, sub_value in value.items():
                    if isinstance(sub_value, dict) and 'new' in sub_value:
                        # New entity
                        full_snapshot[key][sub_key] = sub_value['data']
                    else:
                        # Modified entity
                        if sub_key not in full_snapshot[key]:
                            full_snapshot[key][sub_key] = {}
                        full_snapshot[key][sub_key].update(sub_value)
            else:
                # Simple value change
                full_snapshot[key] = value

        return full_snapshot

    def _deserialize_actor_state(self, data: Dict[str, Any]):
        """Deserialize actor state from dictionary."""
        # This would create an actual ActorState object in a real implementation
        # For now, return the data as-is
        return data

    def _deserialize_role_state(self, data: Dict[str, Any]):
        """Deserialize role state from dictionary."""
        return data

    def _deserialize_obligation_state(self, data: Dict[str, Any]):
        """Deserialize obligation state from dictionary."""
        return data

    def _deserialize_context_state(self, data: Dict[str, Any]):
        """Deserialize context state from dictionary."""
        return data

    def _deserialize_conflict(self, data: Dict[str, Any]):
        """Deserialize conflict from dictionary."""
        return data

    def compare_snapshots(self, snapshot_id1: str, snapshot_id2: str,
                         comparison_type: str = 'full') -> Dict[str, Any]:
        """
        Compare two snapshots and generate a diff.

        Args:
            snapshot_id1: First snapshot ID
            snapshot_id2: Second snapshot ID
            comparison_type: Type of comparison (full, structural, metrics)

        Returns:
            Comparison results
        """
        self.performance_metrics["snapshots_compared"] += 1

        if snapshot_id1 not in self.snapshots or snapshot_id2 not in self.snapshots:
            raise ValueError("One or both snapshots not found")

        # Get snapshot data
        snap1_data = self.snapshots[snapshot_id1]
        snap2_data = self.snapshots[snapshot_id2]

        meta1 = self.snapshot_metadata[snapshot_id1]
        meta2 = self.snapshot_metadata[snapshot_id2]

        # Decompress if necessary
        if meta1.get('compression_applied'):
            snap1_data = self._decompress_snapshot(snap1_data)
        if meta2.get('compression_applied'):
            snap2_data = self._decompress_snapshot(snap2_data)

        comparison = {
            'snapshot1': {'id': snapshot_id1, 'step': meta1['step'], 'created_at': meta1['created_at']},
            'snapshot2': {'id': snapshot_id2, 'step': meta2['step'], 'created_at': meta2['created_at']},
            'step_difference': meta2['step'] - meta1['step'],
            'time_difference_seconds': (meta2['created_at'] - meta1['created_at']).total_seconds(),
            'differences': {}
        }

        if comparison_type == 'metrics':
            comparison['differences'] = self._compare_snapshot_metrics(snap1_data, snap2_data)
        elif comparison_type == 'structural':
            comparison['differences'] = self._compare_snapshot_structure(snap1_data, snap2_data)
        else:  # full comparison
            comparison['differences'] = self._compare_snapshots_full(snap1_data, snap2_data)

        return comparison

    def _compare_snapshot_metrics(self, snap1: Dict[str, Any], snap2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare key metrics between snapshots."""
        differences = {}

        # Compare tension
        tension1 = snap1.get('total_tension', 0)
        tension2 = snap2.get('total_tension', 0)
        if abs(tension2 - tension1) > 0.01:
            differences['tension_change'] = {
                'from': tension1,
                'to': tension2,
                'difference': tension2 - tension1,
                'percentage_change': ((tension2 - tension1) / max(tension1, 0.01)) * 100
            }

        # Compare actor metrics
        actor1 = snap1.get('actor_state', {})
        actor2 = snap2.get('actor_state', {})

        for metric in ['current_tension', 'identity_coherence', 'identity_strain']:
            val1 = actor1.get(metric, 0)
            val2 = actor2.get(metric, 0)
            if abs(val2 - val1) > 0.01:
                differences[f'actor_{metric}'] = {
                    'from': val1,
                    'to': val2,
                    'difference': val2 - val1
                }

        return differences

    def _compare_snapshot_structure(self, snap1: Dict[str, Any], snap2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare structural elements between snapshots."""
        differences = {}

        # Compare role counts
        roles1 = len(snap1.get('role_states', {}))
        roles2 = len(snap2.get('role_states', {}))
        if roles1 != roles2:
            differences['role_count'] = {'from': roles1, 'to': roles2, 'difference': roles2 - roles1}

        # Compare obligation counts
        obligations1 = len(snap1.get('obligation_states', {}))
        obligations2 = len(snap2.get('obligation_states', {}))
        if obligations1 != obligations2:
            differences['obligation_count'] = {'from': obligations1, 'to': obligations2, 'difference': obligations2 - obligations1}

        # Compare active conflicts
        conflicts1 = len(snap1.get('active_conflicts', []))
        conflicts2 = len(snap2.get('active_conflicts', []))
        if conflicts1 != conflicts2:
            differences['active_conflicts'] = {'from': conflicts1, 'to': conflicts2, 'difference': conflicts2 - conflicts1}

        return differences

    def _compare_snapshots_full(self, snap1: Dict[str, Any], snap2: Dict[str, Any]) -> Dict[str, Any]:
        """Perform full comparison between snapshots."""
        differences = {}

        # Start with metrics comparison
        differences.update(self._compare_snapshot_metrics(snap1, snap2))

        # Add structural comparison
        differences.update(self._compare_snapshot_structure(snap1, snap2))

        # Deep comparison of all fields
        all_keys = set(snap1.keys()) | set(snap2.keys())

        for key in all_keys:
            val1 = snap1.get(key)
            val2 = snap2.get(key)

            if val1 != val2:
                if isinstance(val1, dict) and isinstance(val2, dict):
                    # Compare nested dictionaries
                    nested_diff = self._compare_nested_dicts(val1, val2)
                    if nested_diff:
                        differences[key] = nested_diff
                else:
                    differences[key] = {'from': val1, 'to': val2}

        return differences

    def _compare_nested_dicts(self, dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare nested dictionaries."""
        differences = {}

        all_keys = set(dict1.keys()) | set(dict2.keys())

        for key in all_keys:
            val1 = dict1.get(key)
            val2 = dict2.get(key)

            if val1 != val2:
                differences[key] = {'from': val1, 'to': val2}

        return differences

    def _compress_snapshot(self, snapshot_data: Dict[str, Any]) -> bytes:
        """Compress snapshot data."""
        json_str = json.dumps(snapshot_data, default=str, separators=(',', ':'))
        return pickle.dumps(json_str)  # Simple compression for demo

    def _decompress_snapshot(self, compressed_data: bytes) -> Dict[str, Any]:
        """Decompress snapshot data."""
        json_str = pickle.loads(compressed_data)
        return json.loads(json_str)

    def _maintain_snapshot_limits(self, simulation_id: str):
        """Maintain snapshot limits per simulation."""
        snapshots = self.simulation_snapshots[simulation_id]

        if len(snapshots) > self.max_snapshots_per_simulation:
            # Remove oldest snapshots
            snapshots_to_remove = len(snapshots) - self.max_snapshots_per_simulation

            for i in range(snapshots_to_remove):
                old_snapshot_id = snapshots.pop(0)

                # Clean up related data
                if old_snapshot_id in self.snapshots:
                    del self.snapshots[old_snapshot_id]
                if old_snapshot_id in self.snapshot_metadata:
                    del self.snapshot_metadata[old_snapshot_id]

            logger.info(f"Cleaned up {snapshots_to_remove} old snapshots for simulation {simulation_id}")

    def get_simulation_snapshots(self, simulation_id: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Get all snapshots for a simulation with optional filtering.

        Args:
            simulation_id: ID of the simulation
            filters: Optional filters to apply

        Returns:
            List of snapshot metadata
        """
        if simulation_id not in self.simulation_snapshots:
            return []

        snapshot_ids = self.simulation_snapshots[simulation_id]
        snapshots = []

        for snap_id in snapshot_ids:
            if snap_id in self.snapshot_metadata:
                metadata = self.snapshot_metadata[snap_id]

                # Apply filters
                if filters:
                    include = True
                    if 'snapshot_type' in filters and metadata.get('snapshot_type') != filters['snapshot_type']:
                        include = False
                    if 'min_step' in filters and metadata.get('step', 0) < filters['min_step']:
                        include = False
                    if 'max_step' in filters and metadata.get('step', 0) > filters['max_step']:
                        include = False

                    if not include:
                        continue

                snapshots.append(metadata)

        return snapshots

    def delete_snapshot(self, snapshot_id: str) -> bool:
        """
        Delete a snapshot.

        Args:
            snapshot_id: ID of snapshot to delete

        Returns:
            True if deleted successfully
        """
        if snapshot_id not in self.snapshots:
            return False

        # Get simulation ID before deletion
        metadata = self.snapshot_metadata.get(snapshot_id, {})
        simulation_id = metadata.get('simulation_id')

        # Remove from all storage
        del self.snapshots[snapshot_id]
        if snapshot_id in self.snapshot_metadata:
            del self.snapshot_metadata[snapshot_id]

        if simulation_id and snapshot_id in self.simulation_snapshots[simulation_id]:
            self.simulation_snapshots[simulation_id].remove(snapshot_id)

        # Clean up compression cache
        if snapshot_id in self.compression_cache:
            del self.compression_cache[snapshot_id]

        self.performance_metrics["storage_operations"] += 1

        logger.info(f"Deleted snapshot {snapshot_id}")

        return True

    def cleanup_old_snapshots(self, retention_days: Optional[int] = None):
        """
        Clean up old snapshots based on retention policy.

        Args:
            retention_days: Override default retention days
        """
        if retention_days is None:
            retention_days = self.cleanup_retention_days

        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        deleted_count = 0

        # Find snapshots to delete
        snapshots_to_delete = []
        for snap_id, metadata in self.snapshot_metadata.items():
            if metadata['created_at'] < cutoff_date:
                snapshots_to_delete.append(snap_id)

        # Delete snapshots
        for snap_id in snapshots_to_delete:
            self.delete_snapshot(snap_id)
            deleted_count += 1

        self.performance_metrics["cleanup_operations"] += 1

        if deleted_count > 0:
            logger.info(f"Cleaned up {deleted_count} snapshots older than {retention_days} days")

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get engine performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage information and statistics."""
        total_snapshots = len(self.snapshots)
        total_size = sum(len(json.dumps(data, default=str)) for data in self.snapshots.values())

        # Calculate compression ratio if applicable
        compressed_snapshots = sum(1 for meta in self.snapshot_metadata.values() if meta.get('compression_applied'))
        if compressed_snapshots > 0:
            original_sizes = [meta['data_size'] for meta in self.snapshot_metadata.values() if 'data_size' in meta]
            compressed_sizes = [meta['compressed_size'] for meta in self.snapshot_metadata.values() if 'compressed_size' in meta]
            if original_sizes and compressed_sizes:
                avg_compression_ratio = sum(compressed_sizes) / sum(original_sizes)
            else:
                avg_compression_ratio = 1.0
        else:
            avg_compression_ratio = 1.0

        return {
            'total_snapshots': total_snapshots,
            'total_storage_size_bytes': total_size,
            'average_snapshot_size_bytes': total_size / max(total_snapshots, 1),
            'compressed_snapshots': compressed_snapshots,
            'compression_ratio': avg_compression_ratio,
            'simulations_with_snapshots': len(self.simulation_snapshots),
            'oldest_snapshot_age_days': self._get_oldest_snapshot_age()
        }

    def _get_oldest_snapshot_age(self) -> Optional[float]:
        """Get the age of the oldest snapshot in days."""
        if not self.snapshot_metadata:
            return None

        oldest_date = min(meta['created_at'] for meta in self.snapshot_metadata.values())
        age = (datetime.utcnow() - oldest_date).total_seconds() / (24 * 3600)

        return age
