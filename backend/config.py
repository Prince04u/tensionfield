"""
TensionField Configuration Module

Comprehensive configuration for the Role, Obligation & Expectation Conflict Engine.
Manages all system parameters, simulation constants, and operational settings.
"""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class SimulationMode(Enum):
    """Enumeration of simulation execution modes."""
    REALTIME = "realtime"
    BATCH = "batch"
    OPTIMIZATION = "optimization"
    SCENARIO_ANALYSIS = "scenario_analysis"


class DatabaseType(Enum):
    """Supported database types."""
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"


@dataclass
class DatabaseConfig:
    """Database configuration settings."""
    type: DatabaseType = DatabaseType.SQLITE
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    name: str = os.getenv("DB_NAME", "tensionfield")
    user: str = os.getenv("DB_USER", "tensionfield")
    password: str = os.getenv("DB_PASSWORD", "tensionfield")
    pool_size: int = int(os.getenv("DB_POOL_SIZE", "20"))
    max_overflow: int = int(os.getenv("DB_MAX_OVERFLOW", "30"))
    pool_timeout: int = int(os.getenv("DB_POOL_TIMEOUT", "30"))

    @property
    def url(self) -> str:
        """Generate database URL from configuration."""
        if self.type == DatabaseType.POSTGRESQL:
            return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        elif self.type == DatabaseType.MYSQL:
            return f"mysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        else:
            return f"sqlite:///{self.name}.db"


@dataclass
class RedisConfig:
    """Redis configuration for caching and message queuing."""
    host: str = os.getenv("REDIS_HOST", "localhost")
    port: int = int(os.getenv("REDIS_PORT", "6379"))
    db: int = int(os.getenv("REDIS_DB", "0"))
    password: Optional[str] = os.getenv("REDIS_PASSWORD")
    max_connections: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "20"))

    @property
    def url(self) -> str:
        """Generate Redis URL from configuration."""
        auth = f":{self.password}@" if self.password else ""
        return f"redis://{auth}{self.host}:{self.port}/{self.db}"


@dataclass
class SimulationConfig:
    """Core simulation parameters and constants."""
    # Time step configuration
    default_dt: float = 1.0
    min_dt: float = 0.01
    max_dt: float = 10.0
    adaptive_timestep: bool = True

    # Actor capacity limits
    max_actor_capacity: float = 10.0
    base_actor_capacity: float = 1.0
    capacity_decay_rate: float = 0.05

    # Role parameters
    max_roles_per_actor: int = 50
    role_activation_threshold: float = 0.1
    role_deactivation_threshold: float = 0.01
    role_priority_range: tuple = (0.0, 1.0)

    # Obligation parameters
    obligation_load_range: tuple = (0.0, 5.0)
    deadline_pressure_multiplier: float = 2.0
    fulfillment_cost_base: float = 0.1

    # Tension parameters
    tension_accumulation_rate: float = 0.1
    tension_decay_rate: float = 0.02
    tension_threshold_critical: float = 8.0
    tension_threshold_warning: float = 5.0

    # Conflict detection
    conflict_threshold: float = 0.7
    spillover_probability: float = 0.3
    escalation_rate: float = 0.15

    # Identity parameters
    identity_strain_threshold: float = 0.8
    coherence_decay_rate: float = 0.03
    role_collapse_probability: float = 0.1

    # Context parameters
    context_pressure_range: tuple = (0.0, 3.0)
    context_decay_rate: float = 0.1
    max_active_contexts: int = 20

    # Performance limits
    max_simulation_steps: int = 10000
    max_parallel_simulations: int = 100
    snapshot_frequency: int = 50


@dataclass
class EngineConfig:
    """Configuration for individual engine components."""
    # Computation parameters
    numerical_precision: float = 1e-6
    convergence_threshold: float = 1e-4
    max_iterations: int = 1000

    # Memory management
    cache_size: int = 10000
    batch_size: int = 100
    worker_threads: int = 4

    # Logging and monitoring
    enable_profiling: bool = True
    log_level: str = "INFO"
    metrics_collection: bool = True


@dataclass
class APIConfig:
    """API server configuration."""
    host: str = os.getenv("API_HOST", "0.0.0.0")
    port: int = int(os.getenv("API_PORT", "8000"))
    workers: int = int(os.getenv("API_WORKERS", "4"))
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"

    # CORS settings
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = field(default_factory=lambda: ["*"])
    cors_allow_headers: List[str] = field(default_factory=lambda: ["*"])


@dataclass
class DSLConfig:
    """DSL compilation and validation settings."""
    max_program_size: int = 1000000  # characters
    max_compilation_time: float = 30.0  # seconds
    enable_optimization: bool = True
    strict_mode: bool = True

    # Parser limits
    max_nesting_depth: int = 100
    max_tokens: int = 100000
    max_errors: int = 100


@dataclass
class AnalyticsConfig:
    """Analytics and visualization settings."""
    enable_real_time_metrics: bool = True
    metrics_retention_days: int = 30
    dashboard_refresh_interval: int = 5  # seconds

    # Visualization parameters
    heatmap_resolution: int = 100
    timeline_max_points: int = 1000
    graph_layout_algorithm: str = "spring"


@dataclass
class TensionFieldConfig:
    """Master configuration class for TensionField system."""
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    redis: RedisConfig = field(default_factory=RedisConfig)
    simulation: SimulationConfig = field(default_factory=SimulationConfig)
    engine: EngineConfig = field(default_factory=EngineConfig)
    api: APIConfig = field(default_factory=APIConfig)
    dsl: DSLConfig = field(default_factory=DSLConfig)
    analytics: AnalyticsConfig = field(default_factory=AnalyticsConfig)

    # Environment settings
    environment: str = os.getenv("ENVIRONMENT", "development")
    version: str = "3.0.0"

    # Feature flags
    enable_experimental_features: bool = False
    enable_debug_logging: bool = True
    enable_performance_monitoring: bool = True

    def __post_init__(self):
        """Post-initialization validation and setup."""
        self._validate_configuration()
        self._setup_environment()

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key with optional default."""
        return getattr(self, key, default)

    def _validate_configuration(self):
        """Validate configuration parameters."""
        # Validate simulation parameters
        assert self.simulation.min_dt > 0, "Minimum timestep must be positive"
        assert self.simulation.max_dt > self.simulation.min_dt, "Maximum timestep must exceed minimum"
        assert 0 <= self.simulation.role_priority_range[0] < self.simulation.role_priority_range[1] <= 1, "Invalid role priority range"

        # Validate tension parameters
        assert self.simulation.tension_decay_rate >= 0, "Tension decay rate must be non-negative"
        assert self.simulation.tension_threshold_critical > self.simulation.tension_threshold_warning > 0, "Invalid tension thresholds"

        # Validate API parameters
        assert self.api.port > 0 and self.api.port < 65536, "Invalid port number"
        assert self.api.workers > 0, "Must have at least one worker"

    def _setup_environment(self):
        """Setup environment-specific configurations."""
        if self.environment == "production":
            self.enable_debug_logging = False
            self.enable_experimental_features = False
        elif self.environment == "testing":
            self.database.name = f"{self.database.name}_test"
            self.redis.db = 1

    def get_engine_params(self, engine_name: str) -> Dict[str, Any]:
        """Get engine-specific parameters."""
        engine_params = {
            "role_engine": {
                "max_roles": self.simulation.max_roles_per_actor,
                "activation_threshold": self.simulation.role_activation_threshold,
                "priority_boost_factor": 1.5
            },
            "obligation_engine": {
                "load_scaling_factor": 2.0,
                "deadline_sensitivity": self.simulation.deadline_pressure_multiplier,
                "cost_amortization_period": 10
            },
            "tension_engine": {
                "accumulation_coefficient": self.simulation.tension_accumulation_rate,
                "decay_coefficient": self.simulation.tension_decay_rate,
                "overload_threshold": self.simulation.tension_threshold_critical
            },
            "conflict_detector": {
                "similarity_threshold": self.simulation.conflict_threshold,
                "cascade_probability": self.simulation.spillover_probability,
                "resolution_attempts": 5
            },
            "identity_engine": {
                "strain_sensitivity": 1.2,
                "coherence_minimum": 0.1,
                "collapse_trigger_ratio": 0.9
            }
        }
        return engine_params.get(engine_name, {})

    def get_simulation_limits(self) -> Dict[str, Any]:
        """Get simulation resource limits."""
        return {
            "max_steps": self.simulation.max_simulation_steps,
            "max_parallel": self.simulation.max_parallel_simulations,
            "memory_limit_mb": 1024,
            "cpu_limit_percent": 80
        }

    def get_caching_config(self) -> Dict[str, Any]:
        """Get caching configuration."""
        return {
            "redis_url": self.redis.url,
            "cache_ttl_seconds": 3600,
            "cache_max_size": self.engine.cache_size,
            "enable_compression": True
        }

    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring and observability configuration."""
        return {
            "enable_metrics": self.analytics.enable_real_time_metrics,
            "metrics_interval": 10,
            "log_level": self.engine.log_level,
            "profiling_enabled": self.engine.enable_profiling
        }


# Global configuration instance
config = TensionFieldConfig()


def get_config() -> TensionFieldConfig:
    """Get the global configuration instance."""
    return config


def reload_config() -> TensionFieldConfig:
    """Reload configuration from environment variables."""
    global config
    config = TensionFieldConfig()
    return config


def validate_config() -> List[str]:
    """Validate the current configuration and return any errors."""
    errors = []

    try:
        config._validate_configuration()
    except AssertionError as e:
        errors.append(str(e))
    except Exception as e:
        errors.append(f"Configuration validation failed: {e}")

    return errors
