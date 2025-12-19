#!/usr/bin/env python3
"""
TENSIONFIELD Quick Start Script

Simple script to run the TENSIONFIELD demonstration.
This script handles all the setup and runs a complete simulation.

Usage:
    python run_demo.py
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Run the TENSIONFIELD demo."""

    print("🎯 TENSIONFIELD - Role, Obligation & Expectation Conflict Engine")
    print("=" * 70)
    print()

    # Check if we're in the right directory
    if not Path("demo_scenario.py").exists():
        print("❌ Error: demo_scenario.py not found. Please run from the tensionfield directory.")
        sys.exit(1)

    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8+ required")
        sys.exit(1)

    print("✅ Python version check passed")
    print("✅ Demo script found")

    # Run the demo
    print("\n🚀 Starting simulation demo...")
    print("-" * 40)

    try:
        result = subprocess.run([sys.executable, "demo_scenario.py"],
                              capture_output=True, text=True, cwd=Path.cwd())

        if result.returncode == 0:
            print("\n✅ Demo completed successfully!")
            print("\n📊 Simulation Results Summary:")
            print(result.stdout.split("SIMULATION RESULTS")[-1] if "SIMULATION RESULTS" in result.stdout else "Results displayed above")
        else:
            print("❌ Demo failed:")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted")
    except Exception as e:
        print(f"❌ Error running demo: {e}")
        sys.exit(1)

    print("\n🎉 TENSIONFIELD demo completed!")
    print("\nNext steps:")
    print("  • Run 'python -m uvicorn backend.app:app' to start the API server")
    print("  • Open frontend/index.html in your browser for the web interface")
    print("  • Check the README.md for detailed usage instructions")

if __name__ == "__main__":
    main()
