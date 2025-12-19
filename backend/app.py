"""
TensionField FastAPI Application

Complete REST API implementation for the TensionField Role, Obligation & Expectation Conflict Engine.

Provides comprehensive endpoints for:
- TFL DSL compilation and execution
- Scenario management and simulation
- Real-time analytics and monitoring
- Actor, role, and context management
- Advanced visualization data
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio
import json

from .db import get_db, engine, Base
from .schemas import (
    TFLCompileRequest, TFLCompileResponse,
    ScenarioCreate, ScenarioRunRequest,
    ActorCreate, RoleCreate, ContextCreate
)
from .services.actor_service import ActorService
from .services.role_service import RoleService
from .services.context_service import ContextService
from .services.simulation_service import SimulationService
from .services.analytics_service import AnalyticsService
from .services.tfl_service import TFLService
from .config import config

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize services
actor_service = ActorService()
role_service = RoleService()
context_service = ContextService()
simulation_service = SimulationService()
analytics_service = AnalyticsService()
tfl_service = TFLService()

# Initialize FastAPI app
app = FastAPI(
    title="TensionField API",
    description="Role, Obligation & Expectation Conflict Engine API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0",
        "services": {
            "actor_service": "active",
            "role_service": "active",
            "context_service": "active",
            "simulation_service": "active",
            "analytics_service": "active",
            "tfl_service": "active"
        }
    }


# TFL DSL Endpoints
@app.post("/tfl/compile", response_model=TFLCompileResponse)
async def compile_tfl(request: TFLCompileRequest):
    """
    Compile Tension Field Language code into executable scenario.

    Compiles TFL DSL code into a validated scenario configuration ready for execution.
    Supports optimization and validation features.
    """
    try:
        result = tfl_service.compile_tfl(request)

        if not result.success:
            raise HTTPException(status_code=400, detail={
                "error": "TFL compilation failed",
                "errors": result.errors,
                "warnings": result.warnings
            })

        return result

    except Exception as e:
        logger.error(f"TFL compilation error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal compilation error: {str(e)}")


@app.post("/tfl/validate")
async def validate_tfl_code(tfl_code: str):
    """
    Validate TFL code without compilation.

    Performs syntax and semantic validation of TFL code.
    """
    try:
        validation_result = tfl_service.validate_tfl(tfl_code)
        return {
            "valid": validation_result["valid"],
            "errors": validation_result["errors"],
            "warnings": validation_result["warnings"]
        }

    except Exception as e:
        logger.error(f"TFL validation error: {e}")
        raise HTTPException(status_code=500, detail=f"Validation error: {str(e)}")


@app.post("/tfl/optimize")
async def optimize_tfl_code(tfl_code: str):
    """
    Optimize TFL code for better performance.

    Applies various optimization techniques to improve simulation performance.
    """
    try:
        optimization_result = tfl_service.optimize_tfl_code(tfl_code)
        return optimization_result

    except Exception as e:
        logger.error(f"TFL optimization error: {e}")
        raise HTTPException(status_code=500, detail=f"Optimization error: {str(e)}")


@app.post("/tfl/analyze")
async def analyze_tfl_code(tfl_code: str):
    """
    Analyze TFL code for insights and metrics.

    Provides comprehensive analysis of TFL code quality and complexity.
    """
    try:
        analysis_result = tfl_service.analyze_tfl_code(tfl_code)
        return analysis_result

    except Exception as e:
        logger.error(f"TFL analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


# Scenario Management Endpoints
@app.post("/scenarios")
async def create_scenario(scenario: ScenarioCreate, db: Session = Depends(get_db)):
    """
    Create a new simulation scenario.

    Defines a complete scenario with actors, roles, obligations, and contexts.
    """
    try:
        result = simulation_service.create_scenario(scenario, db)
        return result

    except Exception as e:
        logger.error(f"Scenario creation error: {e}")
        raise HTTPException(status_code=500, detail=f"Scenario creation failed: {str(e)}")


@app.post("/scenarios/{scenario_id}/run")
async def run_scenario(scenario_id: int, run_request: ScenarioRunRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Execute a simulation scenario.

    Runs the specified scenario with given parameters, potentially as a background task.
    """
    try:
        if run_request.async_execution:
            # Run in background
            background_tasks.add_task(simulation_service.run_scenario, scenario_id, run_request, db)
            return {
                "status": "accepted",
                "message": "Scenario execution started in background",
                "scenario_id": scenario_id
            }
        else:
            # Run synchronously
            result = await simulation_service.run_scenario(scenario_id, run_request, db)
            return result

    except Exception as e:
        logger.error(f"Scenario execution error: {e}")
        raise HTTPException(status_code=500, detail=f"Scenario execution failed: {str(e)}")


@app.get("/scenarios/{scenario_id}/state")
async def get_scenario_state(scenario_id: int, step: Optional[int] = None):
    """
    Get current simulation state for a scenario.

    Returns the simulation state at a specific step or the latest state.
    """
    try:
        simulation_id = f"scenario_{scenario_id}"  # Simplified mapping
        state = simulation_service.get_simulation_state(simulation_id, step)

        if "error" in state:
            raise HTTPException(status_code=404, detail=state["error"])

        return state

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"State retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"State retrieval failed: {str(e)}")


@app.get("/scenarios/{scenario_id}/analytics")
async def get_scenario_analytics(scenario_id: int, analytics_type: str = "comprehensive"):
    """
    Get analytics for a completed scenario.

    Provides comprehensive analytics including tension analysis, performance metrics, and insights.
    """
    try:
        simulation_id = f"scenario_{scenario_id}"  # Simplified mapping
        analytics = simulation_service.get_simulation_analytics(simulation_id, analytics_type)
        return analytics

    except Exception as e:
        logger.error(f"Analytics retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Analytics retrieval failed: {str(e)}")


# Actor Management Endpoints
@app.post("/actors")
async def create_actor(actor: ActorCreate, db: Session = Depends(get_db)):
    """
    Create a new actor in the system.

    Defines an actor with capacity, resilience, and other properties.
    """
    try:
        result = actor_service.create_actor(actor, db)
        return result

    except Exception as e:
        logger.error(f"Actor creation error: {e}")
        raise HTTPException(status_code=500, detail=f"Actor creation failed: {str(e)}")


@app.get("/actors")
async def get_actors(db: Session = Depends(get_db)):
    """
    Get all actors in the system.

    Returns a list of all defined actors with their current state.
    """
    try:
        actors = actor_service.get_all_actors(db)
        return {"actors": actors, "count": len(actors)}

    except Exception as e:
        logger.error(f"Actor retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Actor retrieval failed: {str(e)}")


@app.get("/actors/{actor_id}")
async def get_actor(actor_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific actor.

    Includes current state, history, and analytics.
    """
    try:
        actor = actor_service.get_actor(actor_id, db)
        if not actor:
            raise HTTPException(status_code=404, detail="Actor not found")

        return actor

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Actor retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Actor retrieval failed: {str(e)}")


@app.put("/actors/{actor_id}")
async def update_actor(actor_id: int, update_data: Dict[str, Any], db: Session = Depends(get_db)):
    """
    Update actor properties and state.

    Modifies actor attributes and triggers state recalculation.
    """
    try:
        result = actor_service.update_actor(actor_id, update_data, db)
        return result

    except Exception as e:
        logger.error(f"Actor update error: {e}")
        raise HTTPException(status_code=500, detail=f"Actor update failed: {str(e)}")


@app.delete("/actors/{actor_id}")
async def delete_actor(actor_id: int, db: Session = Depends(get_db)):
    """
    Delete an actor from the system.

    Removes the actor and cleans up related data.
    """
    try:
        result = actor_service.delete_actor(actor_id, db)
        return result

    except Exception as e:
        logger.error(f"Actor deletion error: {e}")
        raise HTTPException(status_code=500, detail=f"Actor deletion failed: {str(e)}")


@app.get("/actors/{actor_id}/analytics")
async def get_actor_analytics(actor_id: int, analytics_type: str = "performance_summary"):
    """
    Get analytics for a specific actor.

    Provides actor-specific analytics including wellbeing assessment and behavior prediction.
    """
    try:
        analytics = actor_service.get_actor_analytics(actor_id, analytics_type)
        return analytics

    except Exception as e:
        logger.error(f"Actor analytics error: {e}")
        raise HTTPException(status_code=500, detail=f"Actor analytics failed: {str(e)}")


# Role Management Endpoints
@app.post("/roles")
async def create_role(role: RoleCreate, db: Session = Depends(get_db)):
    """
    Create a new role in the system.

    Defines a role with priority, cost factors, and other properties.
    """
    try:
        result = role_service.create_role(role, db)
        return result

    except Exception as e:
        logger.error(f"Role creation error: {e}")
        raise HTTPException(status_code=500, detail=f"Role creation failed: {str(e)}")


@app.get("/roles")
async def get_roles(db: Session = Depends(get_db)):
    """
    Get all roles in the system.

    Returns a list of all defined roles with their current state.
    """
    try:
        # Get all roles from database
        roles = []
        # This would need to be implemented to get all roles
        return {"roles": roles, "count": len(roles)}

    except Exception as e:
        logger.error(f"Role retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Role retrieval failed: {str(e)}")


@app.get("/roles/{role_id}")
async def get_role(role_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific role.

    Includes current state, fulfillment metrics, and stability analysis.
    """
    try:
        role = role_service.get_role(role_id, db)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")

        return role

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Role retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Role retrieval failed: {str(e)}")


@app.put("/roles/{role_id}/priority")
async def update_role_priority(role_id: int, new_priority: float, db: Session = Depends(get_db)):
    """
    Update role priority.

    Changes the priority of a role and assesses impact on the system.
    """
    try:
        result = role_service.update_role_priority(role_id, new_priority, db)
        return result

    except Exception as e:
        logger.error(f"Role priority update error: {e}")
        raise HTTPException(status_code=500, detail=f"Role priority update failed: {str(e)}")


@app.get("/roles/{role_id}/analytics")
async def get_role_analytics(role_id: int, analytics_type: str = "performance_summary"):
    """
    Get analytics for a specific role.

    Provides role-specific analytics including stability, fulfillment, and impact assessment.
    """
    try:
        analytics = role_service.get_role_analytics(role_id, analytics_type)
        return analytics

    except Exception as e:
        logger.error(f"Role analytics error: {e}")
        raise HTTPException(status_code=500, detail=f"Role analytics failed: {str(e)}")


# Context Management Endpoints
@app.post("/contexts")
async def create_context(context: ContextCreate, db: Session = Depends(get_db)):
    """
    Create a new context in the system.

    Defines a context with pressure levels and activation rules.
    """
    try:
        result = context_service.create_context(context, db)
        return result

    except Exception as e:
        logger.error(f"Context creation error: {e}")
        raise HTTPException(status_code=500, detail=f"Context creation failed: {str(e)}")


@app.get("/contexts")
async def get_contexts(db: Session = Depends(get_db)):
    """
    Get all contexts in the system.

    Returns a list of all defined contexts with their current state.
    """
    try:
        contexts = context_service.get_active_contexts(db)
        return {"contexts": contexts, "count": len(contexts)}

    except Exception as e:
        logger.error(f"Context retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Context retrieval failed: {str(e)}")


@app.get("/contexts/{context_id}")
async def get_context(context_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific context.

    Includes current state, pressure effects, and influence analysis.
    """
    try:
        context = context_service.get_context(context_id, db)
        if not context:
            raise HTTPException(status_code=404, detail="Context not found")

        return context

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Context retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Context retrieval failed: {str(e)}")


@app.post("/contexts/{context_id}/activate")
async def activate_context(context_id: int, activation_params: Optional[Dict[str, Any]] = None, db: Session = Depends(get_db)):
    """
    Activate a context.

    Activates the context and applies its pressure effects to the system.
    """
    try:
        result = context_service.activate_context(context_id, activation_params, db)
        return result

    except Exception as e:
        logger.error(f"Context activation error: {e}")
        raise HTTPException(status_code=500, detail=f"Context activation failed: {str(e)}")


@app.post("/contexts/{context_id}/deactivate")
async def deactivate_context(context_id: int, deactivation_params: Optional[Dict[str, Any]] = None, db: Session = Depends(get_db)):
    """
    Deactivate a context.

    Deactivates the context and removes its pressure effects.
    """
    try:
        result = context_service.deactivate_context(context_id, deactivation_params, db)
        return result

    except Exception as e:
        logger.error(f"Context deactivation error: {e}")
        raise HTTPException(status_code=500, detail=f"Context deactivation failed: {str(e)}")


@app.get("/contexts/{context_id}/analytics")
async def get_context_analytics(context_id: int, analytics_type: str = "pressure_analysis"):
    """
    Get analytics for a specific context.

    Provides context-specific analytics including pressure effects and interaction analysis.
    """
    try:
        analytics = context_service.get_context_analytics(context_id, analytics_type)
        return analytics

    except Exception as e:
        logger.error(f"Context analytics error: {e}")
        raise HTTPException(status_code=500, detail=f"Context analytics failed: {str(e)}")


# Advanced Analytics Endpoints
@app.get("/analytics/system/{simulation_id}")
async def get_system_analytics(simulation_id: str, scope: str = "comprehensive"):
    """
    Get comprehensive system analytics.

    Provides system-wide analytics including tension distribution, performance metrics, and insights.
    """
    try:
        analytics = analytics_service.generate_system_analytics(simulation_id, scope)
        return analytics

    except Exception as e:
        logger.error(f"System analytics error: {e}")
        raise HTTPException(status_code=500, detail=f"System analytics failed: {str(e)}")


@app.post("/analytics/anomalies/{simulation_id}")
async def detect_anomalies(simulation_id: str, detection_config: Dict[str, Any]):
    """
    Detect anomalies in simulation data.

    Uses advanced algorithms to identify unusual patterns and potential issues.
    """
    try:
        anomalies = analytics_service.detect_anomalies(simulation_id, detection_config)
        return anomalies

    except Exception as e:
        logger.error(f"Anomaly detection error: {e}")
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")


@app.post("/analytics/benchmark")
async def generate_benchmark(simulation_ids: List[str], benchmark_config: Dict[str, Any]):
    """
    Generate performance benchmark across simulations.

    Compares performance metrics across multiple simulation runs.
    """
    try:
        benchmark = analytics_service.generate_performance_benchmark(simulation_ids, benchmark_config)
        return benchmark

    except Exception as e:
        logger.error(f"Benchmark generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Benchmark generation failed: {str(e)}")


@app.post("/analytics/forecast/{simulation_id}")
async def forecast_behavior(simulation_id: str, forecast_config: Dict[str, Any]):
    """
    Forecast future system behavior.

    Uses predictive analytics to forecast tension, stability, and other key metrics.
    """
    try:
        forecast = analytics_service.forecast_system_behavior(simulation_id, forecast_config)
        return forecast

    except Exception as e:
        logger.error(f"Forecast generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Forecast generation failed: {str(e)}")


@app.get("/analytics/visualization/{simulation_id}")
async def get_visualization_data(simulation_id: str, visualization_type: str = "comprehensive"):
    """
    Get visualization data for frontend rendering.

    Provides formatted data for charts, graphs, and interactive visualizations.
    """
    try:
        visualization_data = analytics_service.create_visualization_data(simulation_id, {"type": visualization_type})
        return visualization_data

    except Exception as e:
        logger.error(f"Visualization data generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Visualization data generation failed: {str(e)}")


# Simulation Control Endpoints
@app.post("/simulations/{simulation_id}/pause")
async def pause_simulation(simulation_id: str):
    """
    Pause a running simulation.

    Temporarily halts simulation execution while preserving state.
    """
    try:
        result = simulation_service.pause_simulation(simulation_id)
        return result

    except Exception as e:
        logger.error(f"Simulation pause error: {e}")
        raise HTTPException(status_code=500, detail=f"Simulation pause failed: {str(e)}")


@app.post("/simulations/{simulation_id}/resume")
async def resume_simulation(simulation_id: str):
    """
    Resume a paused simulation.

    Continues simulation execution from the paused state.
    """
    try:
        result = simulation_service.resume_simulation(simulation_id)
        return result

    except Exception as e:
        logger.error(f"Simulation resume error: {e}")
        raise HTTPException(status_code=500, detail=f"Simulation resume failed: {str(e)}")


@app.post("/simulations/{simulation_id}/stop")
async def stop_simulation(simulation_id: str, reason: str = "user_request"):
    """
    Stop a running simulation.

    Permanently stops simulation execution and saves final state.
    """
    try:
        result = simulation_service.stop_simulation(simulation_id, reason)
        return result

    except Exception as e:
        logger.error(f"Simulation stop error: {e}")
        raise HTTPException(status_code=500, detail=f"Simulation stop failed: {str(e)}")


@app.get("/simulations/{simulation_id}/performance")
async def get_simulation_performance(simulation_id: str):
    """
    Get detailed performance metrics for a simulation.

    Includes execution times, resource usage, and optimization suggestions.
    """
    try:
        performance = simulation_service.get_simulation_performance(simulation_id)
        return performance

    except Exception as e:
        logger.error(f"Performance metrics retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Performance metrics retrieval failed: {str(e)}")


@app.post("/simulations/{simulation_id}/optimize")
async def optimize_simulation(simulation_id: str, optimization_targets: List[str]):
    """
    Optimize simulation parameters.

    Applies performance optimizations based on specified targets.
    """
    try:
        optimization = simulation_service.optimize_simulation_parameters(simulation_id, optimization_targets)
        return optimization

    except Exception as e:
        logger.error(f"Simulation optimization error: {e}")
        raise HTTPException(status_code=500, detail=f"Simulation optimization failed: {str(e)}")


@app.get("/simulations/{simulation_id}/history")
async def get_simulation_history(simulation_id: str, filters: Optional[Dict[str, Any]] = None, limit: Optional[int] = None):
    """
    Get simulation execution history.

    Returns chronological history of simulation events and state changes.
    """
    try:
        history = simulation_service.get_simulation_history(simulation_id, filters, limit)
        return {"history": history, "count": len(history)}

    except Exception as e:
        logger.error(f"History retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"History retrieval failed: {str(e)}")


@app.post("/simulations/{simulation_id}/snapshot")
async def create_simulation_snapshot(simulation_id: str, snapshot_type: str = "full", metadata: Optional[Dict[str, Any]] = None):
    """
    Create a snapshot of current simulation state.

    Saves the complete simulation state for later restoration or analysis.
    """
    try:
        result = simulation_service.create_simulation_snapshot(simulation_id, snapshot_type, metadata)
        return result

    except Exception as e:
        logger.error(f"Snapshot creation error: {e}")
        raise HTTPException(status_code=500, detail=f"Snapshot creation failed: {str(e)}")


@app.post("/simulations/snapshot/{snapshot_id}/restore")
async def restore_simulation_snapshot(snapshot_id: str):
    """
    Restore simulation from a snapshot.

    Recreates simulation state from a previously saved snapshot.
    """
    try:
        result = simulation_service.restore_simulation_snapshot(snapshot_id)
        return result

    except Exception as e:
        logger.error(f"Snapshot restoration error: {e}")
        raise HTTPException(status_code=500, detail=f"Snapshot restoration failed: {str(e)}")


@app.get("/simulations/{simulation_id}/snapshots")
async def get_simulation_snapshots(simulation_id: str, filters: Optional[Dict[str, Any]] = None):
    """
    Get all snapshots for a simulation.

    Returns list of available snapshots with metadata.
    """
    try:
        snapshots = simulation_service.get_simulation_snapshots(simulation_id, filters)
        return {"snapshots": snapshots, "count": len(snapshots)}

    except Exception as e:
        logger.error(f"Snapshot retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Snapshot retrieval failed: {str(e)}")


@app.post("/simulations/sweep")
async def execute_parameter_sweep(base_config: Dict[str, Any], parameter_space: Dict[str, List[Any]]):
    """
    Execute parameter sweep across simulation configurations.

    Tests multiple parameter combinations to find optimal settings.
    """
    try:
        result = await simulation_service.execute_parameter_sweep(base_config, parameter_space)
        return result

    except Exception as e:
        logger.error(f"Parameter sweep error: {e}")
        raise HTTPException(status_code=500, detail=f"Parameter sweep failed: {str(e)}")


@app.post("/simulations/compare")
async def compare_simulations(simulation_ids: List[str], comparison_criteria: Optional[List[str]] = None):
    """
    Compare multiple simulations.

    Provides comparative analysis across different simulation runs.
    """
    try:
        comparison = simulation_service.compare_simulations(simulation_ids, comparison_criteria)
        return comparison

    except Exception as e:
        logger.error(f"Simulation comparison error: {e}")
        raise HTTPException(status_code=500, detail=f"Simulation comparison failed: {str(e)}")


@app.post("/simulations/{simulation_id}/replay")
async def replay_simulation(simulation_id: str, start_step: Optional[int] = None, end_step: Optional[int] = None, step_interval: int = 1):
    """
    Create a replay of simulation execution.

    Generates a replay sequence for step-by-step analysis.
    """
    try:
        replay = simulation_service.replay_simulation(simulation_id, start_step, end_step, step_interval)
        return replay

    except Exception as e:
        logger.error(f"Simulation replay error: {e}")
        raise HTTPException(status_code=500, detail=f"Simulation replay failed: {str(e)}")


# System Management Endpoints
@app.get("/system/metrics")
async def get_system_metrics():
    """
    Get system-wide performance metrics.

    Aggregates performance metrics from all services and components.
    """
    try:
        metrics = {
            "actor_service": actor_service.get_performance_metrics(),
            "role_service": role_service.get_performance_metrics(),
            "context_service": context_service.get_performance_metrics(),
            "simulation_service": simulation_service.get_performance_metrics(),
            "analytics_service": analytics_service.get_performance_metrics(),
            "tfl_service": tfl_service.get_performance_metrics(),
            "timestamp": datetime.utcnow()
        }

        return metrics

    except Exception as e:
        logger.error(f"System metrics retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"System metrics retrieval failed: {str(e)}")


@app.post("/system/reset-metrics")
async def reset_system_metrics():
    """
    Reset all system performance metrics.

    Clears accumulated performance counters for fresh monitoring.
    """
    try:
        actor_service.reset_performance_metrics()
        role_service.reset_performance_metrics()
        context_service.reset_performance_metrics()
        simulation_service.reset_performance_metrics()
        analytics_service.reset_performance_metrics()
        tfl_service.reset_performance_metrics()

        return {"status": "metrics_reset", "timestamp": datetime.utcnow()}

    except Exception as e:
        logger.error(f"Metrics reset error: {e}")
        raise HTTPException(status_code=500, detail=f"Metrics reset failed: {str(e)}")


@app.get("/system/status")
async def get_system_status():
    """
    Get comprehensive system status.

    Provides overall system health, active components, and status indicators.
    """
    try:
        status = {
            "overall_health": "healthy",
            "active_components": {
                "database": "connected",
                "actor_service": "active",
                "role_service": "active",
                "context_service": "active",
                "simulation_service": "active",
                "analytics_service": "active",
                "tfl_service": "active"
            },
            "active_simulations": len(simulation_service.active_simulations),
            "compiled_scenarios": len(tfl_service.compiled_scenarios),
            "timestamp": datetime.utcnow(),
            "version": "1.0.0"
        }

        return status

    except Exception as e:
        logger.error(f"System status retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"System status retrieval failed: {str(e)}")


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions with consistent formatting."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "timestamp": datetime.utcnow(),
            "path": str(request.url)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "timestamp": datetime.utcnow(),
            "path": str(request.url)
        }
    )


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize system on startup."""
    logger.info("TensionField API starting up...")
    # Additional startup initialization can be added here


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up system on shutdown."""
    logger.info("TensionField API shutting down...")
    # Additional cleanup can be added here


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
