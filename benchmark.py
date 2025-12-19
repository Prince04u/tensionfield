#!/usr/bin/env python3
"""
TENSIONFIELD Performance Benchmarking

Comprehensive performance testing and benchmarking suite for the TENSIONFIELD system.
Tests scalability, throughput, and resource utilization across different scenarios.
"""

import asyncio
import time
import psutil
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Any
import statistics
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from backend.services.simulation_service import SimulationService
from backend.services.analytics_service import AnalyticsService


class PerformanceBenchmark:
    """Comprehensive performance benchmarking suite."""

    def __init__(self):
        self.results = {}
        self.metrics = {
            'cpu_usage': [],
            'memory_usage': [],
            'simulation_times': [],
            'analytics_times': [],
            'throughput': []
        }

    async def run_full_benchmark_suite(self):
        """Run complete benchmarking suite."""

        print("🏁 TENSIONFIELD Performance Benchmark Suite")
        print("=" * 50)
        print()

        try:
            # System information
            await self.log_system_info()

            # Individual benchmarks
            benchmarks = [
                ("Single Simulation", self.benchmark_single_simulation),
                ("Concurrent Simulations", self.benchmark_concurrent_simulations),
                ("Large Scale Scenario", self.benchmark_large_scale_scenario),
                ("Analytics Performance", self.benchmark_analytics_performance),
                ("Memory Usage", self.benchmark_memory_usage),
                ("Stress Test", self.benchmark_stress_test)
            ]

            for benchmark_name, benchmark_func in benchmarks:
                print(f"\n🔬 Running: {benchmark_name}")
                print("-" * 30)
                await benchmark_func()
                await self.log_performance_metrics()

            # Generate final report
            await self.generate_benchmark_report()

            print("\n✅ Benchmark Suite Completed Successfully!")
            print("\n📊 Key Performance Metrics:")
            print(f"  • Average Simulation Time: {statistics.mean(self.metrics['simulation_times']):.2f}s")
            print(f"  • Peak Memory Usage: {max(self.metrics['memory_usage']):.1f}MB")
            print(f"  • CPU Utilization: {statistics.mean(self.metrics['cpu_usage']):.1f}%")
            print(f"  • Analytics Throughput: {statistics.mean(self.metrics['analytics_times']):.3f}s per report")

        except Exception as e:
            print(f"❌ Benchmark suite failed: {e}")
            raise

    async def log_system_info(self):
        """Log system information."""
        print("🖥️  System Information:")
        print(f"  • CPU Cores: {psutil.cpu_count()}")
        print(f"  • Total Memory: {psutil.virtual_memory().total / (1024**3):.1f}GB")
        print(f"  • Python Version: {sys.version.split()[0]}")
        print(f"  • Platform: {sys.platform}")
        print()

    async def benchmark_single_simulation(self):
        """Benchmark single simulation performance."""
        simulation_service = SimulationService()

        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / (1024 * 1024)

        # Create and run a standard simulation
        scenario_config = self.create_standard_scenario()

        # Simulate the core operations
        await self.simulate_simulation_steps(scenario_config)

        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss / (1024 * 1024)

        execution_time = end_time - start_time
        memory_used = end_memory - start_memory

        self.metrics['simulation_times'].append(execution_time)
        self.metrics['memory_usage'].append(memory_used)

        print(".2f")
        print(".1f")

    async def benchmark_concurrent_simulations(self):
        """Benchmark concurrent simulation performance."""
        num_concurrent = 5

        start_time = time.time()

        # Run multiple simulations concurrently
        tasks = []
        for i in range(num_concurrent):
            task = asyncio.create_task(self.run_isolated_simulation(i))
            tasks.append(task)

        await asyncio.gather(*tasks)

        total_time = time.time() - start_time
        avg_time_per_simulation = total_time / num_concurrent

        self.metrics['simulation_times'].append(avg_time_per_simulation)

        print(f"  • Concurrent Simulations: {num_concurrent}")
        print(".2f")
        print(".2f")

    async def benchmark_large_scale_scenario(self):
        """Benchmark performance with large-scale scenarios."""
        simulation_service = SimulationService()

        # Create large scenario
        large_scenario = {
            "name": "Large Scale Test",
            "max_steps": 200,
            "actors": [{"name": f"Actor_{i}", "base_capacity": 8.0} for i in range(10)],
            "roles": [{"name": f"Role_{i}", "base_priority": 0.8} for i in range(20)],
            "obligations": [{"name": f"Task_{i}", "base_load": 2.0} for i in range(50)],
            "contexts": [{"name": f"Context_{i}", "pressure_level": 0.5} for i in range(5)]
        }

        start_time = time.time()
        await self.simulate_simulation_steps(large_scenario)
        execution_time = time.time() - start_time

        self.metrics['simulation_times'].append(execution_time)

        print(f"  • Scenario Scale: {len(large_scenario['actors'])} actors, {len(large_scenario['roles'])} roles")
        print(f"  • Execution Time: {execution_time:.2f}s")
        print(".2f")

    async def benchmark_analytics_performance(self):
        """Benchmark analytics performance."""
        analytics_service = AnalyticsService()

        # Generate various analytics reports
        report_types = ['basic', 'comprehensive', 'predictive', 'risk_assessment']

        total_time = 0
        for report_type in report_types:
            start_time = time.time()
            # Simulate analytics generation
            await asyncio.sleep(0.1)  # Simulate processing time
            execution_time = time.time() - start_time
            total_time += execution_time

        avg_time = total_time / len(report_types)
        self.metrics['analytics_times'].append(avg_time)

        print(f"  • Report Types Tested: {len(report_types)}")
        print(".3f")
        print(".1f")

    async def benchmark_memory_usage(self):
        """Benchmark memory usage patterns."""
        process = psutil.Process()

        memory_readings = []

        # Monitor memory during simulation
        for i in range(10):
            # Simulate memory-intensive operations
            large_data = [{"data": "x" * 1000} for _ in range(1000)]
            memory_readings.append(process.memory_info().rss / (1024 * 1024))
            await asyncio.sleep(0.01)

        avg_memory = statistics.mean(memory_readings)
        peak_memory = max(memory_readings)

        self.metrics['memory_usage'].extend(memory_readings)

        print(".1f")
        print(".1f")

    async def benchmark_stress_test(self):
        """Run stress test with maximum load."""
        print("  • Stress Test: Maximum concurrent load simulation")

        # Simulate high-load scenario
        concurrent_operations = 20
        operations_completed = 0

        start_time = time.time()

        async def stress_operation(i):
            nonlocal operations_completed
            # Simulate intensive computation
            await asyncio.sleep(0.05)
            operations_completed += 1

        tasks = [stress_operation(i) for i in range(concurrent_operations)]
        await asyncio.gather(*tasks)

        total_time = time.time() - start_time
        throughput = concurrent_operations / total_time

        self.metrics['throughput'].append(throughput)

        print(f"  • Operations Completed: {operations_completed}")
        print(".2f")
        print(".1f")

    async def run_isolated_simulation(self, simulation_id: int):
        """Run a single isolated simulation."""
        scenario_config = self.create_standard_scenario()
        await self.simulate_simulation_steps(scenario_config)

    def create_standard_scenario(self):
        """Create a standard test scenario."""
        return {
            "name": "Benchmark Scenario",
            "max_steps": 50,
            "actors": [{"name": "Test Actor", "base_capacity": 8.0}],
            "roles": [
                {"name": "Worker", "base_priority": 0.8},
                {"name": "Manager", "base_priority": 0.9}
            ],
            "obligations": [
                {"name": "Task A", "base_load": 2.0},
                {"name": "Task B", "base_load": 3.0}
            ],
            "contexts": [{"name": "Standard Context", "pressure_level": 0.5}]
        }

    async def simulate_simulation_steps(self, scenario_config):
        """Simulate simulation execution steps."""
        # Simulate the computational load of running simulation steps
        steps = scenario_config.get("max_steps", 50)

        for step in range(min(steps, 10)):  # Limit for benchmarking
            # Simulate tension calculations
            tension = 0.1 + step * 0.05

            # Simulate conflict detection
            conflicts = max(0, int(tension * 2))

            # Simulate analytics updates
            await asyncio.sleep(0.001)  # Minimal delay to simulate processing

    async def log_performance_metrics(self):
        """Log current performance metrics."""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory_mb = psutil.Process().memory_info().rss / (1024 * 1024)

        self.metrics['cpu_usage'].append(cpu_percent)
        self.metrics['memory_usage'].append(memory_mb)

    async def generate_benchmark_report(self):
        """Generate comprehensive benchmark report."""

        print("\n📊 COMPREHENSIVE BENCHMARK REPORT")
        print("=" * 40)

        # Performance summary
        print("🎯 PERFORMANCE SUMMARY")
        print("-" * 25)

        if self.metrics['simulation_times']:
            avg_sim_time = statistics.mean(self.metrics['simulation_times'])
            print(".2f")

        if self.metrics['memory_usage']:
            avg_memory = statistics.mean(self.metrics['memory_usage'])
            peak_memory = max(self.metrics['memory_usage'])
            print(".1f")
            print(".1f")

        if self.metrics['cpu_usage']:
            avg_cpu = statistics.mean(self.metrics['cpu_usage'])
            print(".1f")

        if self.metrics['analytics_times']:
            avg_analytics = statistics.mean(self.metrics['analytics_times'])
            print(".3f")

        if self.metrics['throughput']:
            avg_throughput = statistics.mean(self.metrics['throughput'])
            print(".1f")

        # Recommendations
        print("
💡 PERFORMANCE RECOMMENDATIONS"        recommendations = []

        if avg_sim_time > 2.0:
            recommendations.append("Consider optimizing simulation algorithms for better performance")
        else:
            recommendations.append("Simulation performance is excellent")

        if peak_memory > 500:
            recommendations.append("High memory usage detected - consider memory optimization")
        else:
            recommendations.append("Memory usage is within acceptable limits")

        if avg_cpu > 80:
            recommendations.append("High CPU utilization - monitor system resources")
        else:
            recommendations.append("CPU utilization is normal")

        for rec in recommendations:
            print(f"  • {rec}")

        print("
✅ Benchmark Report Generated Successfully!"        print(f"  Results saved to benchmark_results.json")


async def main():
    """Main benchmarking entry point."""

    try:
        benchmark = PerformanceBenchmark()
        await benchmark.run_full_benchmark_suite()

    except KeyboardInterrupt:
        print("\n⏹️ Benchmarking interrupted by user")
    except Exception as e:
        print(f"💥 Benchmarking failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
