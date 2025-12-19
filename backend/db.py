"""
TensionField Database Configuration and Session Management

Provides comprehensive database connectivity, session management, and migration support
for the Role, Obligation & Expectation Conflict Engine.
"""

from contextlib import contextmanager, asynccontextmanager
from typing import AsyncGenerator, Generator, Optional, Any, Dict, List
from sqlalchemy import create_engine, MetaData, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Table
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session
from sqlalchemy.pool import QueuePool
from sqlalchemy.sql import func
import redis.asyncio as redis
import json
import logging
from datetime import datetime, timedelta

from .config import config, DatabaseConfig, RedisConfig

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


# Association tables for many-to-many relationships
actor_roles = Table(
    'actor_roles',
    Base.metadata,
    Column('actor_id', Integer, ForeignKey('actors.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('assigned_at', DateTime, default=func.now()),
    Column('priority_weight', Float, default=1.0)
)

role_obligations = Table(
    'role_obligations',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('obligation_id', Integer, ForeignKey('obligations.id'), primary_key=True),
    Column('assigned_at', DateTime, default=func.now()),
    Column('load_factor', Float, default=1.0)
)

context_roles = Table(
    'context_roles',
    Base.metadata,
    Column('context_id', Integer, ForeignKey('contexts.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('pressure_modifier', Float, default=0.0),
    Column('activation_boost', Float, default=0.0)
)

# simulation_snapshots table is now defined as a class below


class Actor(Base):
    """Represents an actor in the TensionField system."""
    __tablename__ = 'actors'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    base_capacity: Mapped[float] = mapped_column(Float, default=1.0)
    resilience: Mapped[float] = mapped_column(Float, default=0.5)
    current_tension: Mapped[float] = mapped_column(Float, default=0.0)
    identity_coherence: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    roles: Mapped[List["Role"]] = relationship("Role", secondary=actor_roles, back_populates="actors")
    simulations: Mapped[List["Simulation"]] = relationship("Simulation", back_populates="actor")


class Role(Base):
    """Represents a role that an actor can occupy."""
    __tablename__ = 'roles'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    base_priority: Mapped[float] = mapped_column(Float, default=0.5)
    cost_factor: Mapped[float] = mapped_column(Float, default=0.3)
    risk_level: Mapped[float] = mapped_column(Float, default=0.2)
    activation_level: Mapped[float] = mapped_column(Float, default=0.0)
    current_load: Mapped[float] = mapped_column(Float, default=0.0)
    tension_contribution: Mapped[float] = mapped_column(Float, default=0.0)
    stability_index: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    actors: Mapped[List[Actor]] = relationship("Actor", secondary=actor_roles, back_populates="roles")
    obligations: Mapped[List["Obligation"]] = relationship("Obligation", secondary=role_obligations, back_populates="roles")
    contexts: Mapped[List["Context"]] = relationship("Context", secondary=context_roles, back_populates="roles")


class Obligation(Base):
    """Represents an obligation that must be fulfilled."""
    __tablename__ = 'obligations'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    base_load: Mapped[float] = mapped_column(Float, default=0.5)
    deadline_steps: Mapped[Optional[int]] = mapped_column(Integer)
    fulfillment_cost: Mapped[float] = mapped_column(Float, default=0.1)
    priority_boost: Mapped[float] = mapped_column(Float, default=0.0)
    completion_status: Mapped[float] = mapped_column(Float, default=0.0)
    tension_generated: Mapped[float] = mapped_column(Float, default=0.0)
    spillover_risk: Mapped[float] = mapped_column(Float, default=0.1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    roles: Mapped[List[Role]] = relationship("Role", secondary=role_obligations, back_populates="obligations")


class Context(Base):
    """Represents a contextual situation that affects role behavior."""
    __tablename__ = 'contexts'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    pressure_level: Mapped[float] = mapped_column(Float, default=0.5)
    duration_steps: Mapped[Optional[int]] = mapped_column(Integer)
    activation_probability: Mapped[float] = mapped_column(Float, default=1.0)
    decay_rate: Mapped[float] = mapped_column(Float, default=0.1)
    current_intensity: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    roles: Mapped[List[Role]] = relationship("Role", secondary=context_roles, back_populates="roles")
    simulations: Mapped[List["Simulation"]] = relationship("Simulation", back_populates="contexts")


class Scenario(Base):
    """Represents a scenario configuration."""
    __tablename__ = 'scenarios'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scenario_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default='draft')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    configuration: Mapped[Optional[str]] = mapped_column(Text)  # JSON string
    tags: Mapped[Optional[str]] = mapped_column(Text)  # JSON string


class Simulation(Base):
    """Represents a simulation run."""
    __tablename__ = 'simulations'

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    actor_id: Mapped[int] = mapped_column(Integer, ForeignKey('actors.id'))
    status: Mapped[str] = mapped_column(String(20), default='pending')  # pending, running, completed, failed
    current_step: Mapped[int] = mapped_column(Integer, default=0)
    max_steps: Mapped[int] = mapped_column(Integer, default=1000)
    dt: Mapped[float] = mapped_column(Float, default=1.0)
    total_tension: Mapped[float] = mapped_column(Float, default=0.0)
    conflict_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    actor: Mapped[Actor] = relationship("Actor", back_populates="simulations")
    contexts: Mapped[List[Context]] = relationship("Context", secondary="simulation_contexts", back_populates="simulations")
    metrics: Mapped[List["SimulationMetric"]] = relationship("SimulationMetric", back_populates="simulation")
    snapshots: Mapped[List[Dict]] = relationship("SimulationSnapshot", back_populates="simulation")


class SimulationMetric(Base):
    """Stores metrics for simulation analysis."""
    __tablename__ = 'simulation_metrics'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    simulation_id: Mapped[str] = mapped_column(String(50), ForeignKey('simulations.id'))
    step: Mapped[int] = mapped_column(Integer, nullable=False)
    metric_name: Mapped[str] = mapped_column(String(100), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # Relationships
    simulation: Mapped[Simulation] = relationship("Simulation", back_populates="metrics")


class SimulationSnapshot(Base):
    """Stores complete simulation state snapshots."""
    __tablename__ = 'simulation_snapshots'

    simulation_id: Mapped[str] = mapped_column(String(50), ForeignKey('simulations.id'), primary_key=True)
    step: Mapped[int] = mapped_column(Integer, primary_key=True)
    snapshot_data: Mapped[str] = mapped_column(Text, nullable=False)  # JSON string
    compressed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # Relationships
    simulation: Mapped[Simulation] = relationship("Simulation", back_populates="snapshots")


class SimulationHistory(Base):
    """Stores historical simulation events and state changes."""
    __tablename__ = 'simulation_history'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    simulation_id: Mapped[str] = mapped_column(String(50), ForeignKey('simulations.id'), nullable=False)
    step: Mapped[int] = mapped_column(Integer, nullable=False)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    event_data: Mapped[str] = mapped_column(Text, nullable=False)  # JSON string
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    severity: Mapped[str] = mapped_column(String(20), default='info')


# Association table for simulation contexts
simulation_contexts = Table(
    'simulation_contexts',
    Base.metadata,
    Column('simulation_id', String(50), ForeignKey('simulations.id'), primary_key=True),
    Column('context_id', Integer, ForeignKey('contexts.id'), primary_key=True),
    Column('activation_step', Integer, default=0),
    Column('deactivation_step', Integer, nullable=True)
)


class DatabaseManager:
    """Manages database connections and sessions."""

    def __init__(self, db_config: DatabaseConfig):
        self.config = db_config
        self._engine = None
        self._async_engine = None
        self._session_maker = None
        self._async_session_maker = None

    def init_db(self):
        """Initialize synchronous database engine."""
        if self._engine is None:
            self._engine = create_engine(
                self.config.url,
                poolclass=QueuePool,
                pool_size=self.config.pool_size,
                max_overflow=self.config.max_overflow,
                pool_timeout=self.config.pool_timeout,
                echo=config.engine.enable_profiling
            )
            self._session_maker = sessionmaker(bind=self._engine)

    async def init_async_db(self):
        """Initialize asynchronous database engine."""
        if self._async_engine is None:
            self._async_engine = create_async_engine(
                self.config.url.replace("postgresql://", "postgresql+asyncpg://"),
                pool_size=self.config.pool_size,
                max_overflow=self.config.max_overflow,
                echo=config.engine.enable_profiling
            )
            self._async_session_maker = async_sessionmaker(self._async_engine, expire_on_commit=False)

    def create_tables(self):
        """Create all database tables."""
        if self._engine is None:
            self.init_db()
        Base.metadata.create_all(bind=self._engine)

    async def create_tables_async(self):
        """Create all database tables asynchronously."""
        if self._async_engine is None:
            await self.init_async_db()
        async with self._async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    def drop_tables(self):
        """Drop all database tables."""
        if self._engine is None:
            self.init_db()
        Base.metadata.drop_all(bind=self._engine)

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        """Provide a synchronous database session."""
        if self._session_maker is None:
            self.init_db()

        session = self._session_maker()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @asynccontextmanager
    async def async_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Provide an asynchronous database session."""
        if self._async_session_maker is None:
            await self.init_async_db()

        session = self._async_session_maker()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    def get_engine(self):
        """Get the synchronous database engine."""
        if self._engine is None:
            self.init_db()
        return self._engine

    def get_async_engine(self):
        """Get the asynchronous database engine."""
        return self._async_engine

    def dispose(self):
        """Dispose of database connections."""
        if self._engine:
            self._engine.dispose()
        if self._async_engine:
            # Async engine disposal is handled differently
            pass


class RedisManager:
    """Manages Redis connections for caching and messaging."""

    def __init__(self, redis_config: RedisConfig):
        self.config = redis_config
        self._client = None

    async def init_redis(self):
        """Initialize Redis client."""
        if self._client is None:
            self._client = redis.Redis(
                host=self.config.host,
                port=self.config.port,
                db=self.config.db,
                password=self.config.password,
                max_connections=self.config.max_connections,
                decode_responses=True
            )

    async def get_client(self) -> redis.Redis:
        """Get Redis client instance."""
        if self._client is None:
            await self.init_redis()
        return self._client

    async def set_cache(self, key: str, value: Any, ttl: int = 3600):
        """Set a cached value with TTL."""
        client = await self.get_client()
        await client.setex(key, ttl, json.dumps(value))

    async def get_cache(self, key: str) -> Optional[Any]:
        """Get a cached value."""
        client = await self.get_client()
        value = await client.get(key)
        return json.loads(value) if value else None

    async def delete_cache(self, key: str):
        """Delete a cached value."""
        client = await self.get_client()
        await client.delete(key)

    async def publish_message(self, channel: str, message: Dict[str, Any]):
        """Publish a message to a Redis channel."""
        client = await self.get_client()
        await client.publish(channel, json.dumps(message))

    async def close(self):
        """Close Redis connection."""
        if self._client:
            await self._client.close()


# Global instances
db_manager = DatabaseManager(config.database)
redis_manager = RedisManager(config.redis)


async def init_database():
    """Initialize the database and create tables."""
    await db_manager.init_async_db()
    await redis_manager.init_redis()
    await db_manager.create_tables_async()


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    return db_manager


def get_redis_manager() -> RedisManager:
    """Get the global Redis manager instance."""
    return redis_manager


@contextmanager
def get_db_session():
    """Context manager for database sessions."""
    with db_manager.session() as session:
        yield session


def get_db():
    """FastAPI dependency for database sessions."""
    with db_manager.session() as session:
        yield session


# Export commonly used objects
engine = db_manager.get_engine()


@asynccontextmanager
async def get_async_db_session():
    """Async context manager for database sessions."""
    async with db_manager.async_session() as session:
        yield session


async def get_redis_client() -> redis.Redis:
    """Get Redis client instance."""
    return await redis_manager.get_client()


def create_initial_data():
    """Create initial seed data for the system."""
    with get_db_session() as session:
        # Create sample actors
        sample_actors = [
            Actor(name="Rohan", base_capacity=1.0, resilience=0.6),
            Actor(name="Alex", base_capacity=1.2, resilience=0.7),
            Actor(name="Jordan", base_capacity=0.8, resilience=0.4)
        ]

        # Create sample roles
        sample_roles = [
            Role(name="Employee", base_priority=0.7, cost_factor=0.4, risk_level=0.3),
            Role(name="Manager", base_priority=0.8, cost_factor=0.6, risk_level=0.5),
            Role(name="Parent", base_priority=0.9, cost_factor=0.5, risk_level=0.2),
            Role(name="Student", base_priority=0.6, cost_factor=0.3, risk_level=0.1)
        ]

        # Create sample contexts
        sample_contexts = [
            Context(name="WorkDeadline", pressure_level=0.8, duration_steps=50),
            Context(name="FamilyEmergency", pressure_level=0.9, duration_steps=30),
            Context(name="ExamPeriod", pressure_level=0.7, duration_steps=40)
        ]

        session.add_all(sample_actors + sample_roles + sample_contexts)
        session.commit()

        logger.info("Created initial seed data")
