#!/usr/bin/env python3
"""
Test script for Tamaas integration functionality
"""

import sys
import os
import numpy as np
import time
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_tamaas_import():
    """Test Tamaas import and basic functionality"""
    print("=" * 60)
    print("Testing Tamaas Integration")
    print("=" * 60)

    try:
        from core.tamaas_integration import (
            get_tamaas_info,
            check_tamaas_installation,
            create_tamaas_surface_generator,
            create_tamaas_solver
        )

        print("✓ Tamaas integration module imported successfully")

        # Check Tamaas status
        info = get_tamaas_info()
        print(f"\nTamaas Status:")
        print(f"  Available: {info['available']}")
        print(f"  Version: {info['version']}")
        print(f"  Installation: {info['installation_status']}")
        print(f"  Features: {len(info['features'])} features available")

        # Detailed installation check
        status = check_tamaas_installation()
        print(f"\nDetailed Status:")
        for check in status['imports']:
            print(f"  {check}")

        if status['recommendations']:
            print(f"\nRecommendations:")
            for rec in status['recommendations']:
                print(f"  • {rec}")

        return True

    except Exception as e:
        print(f"✗ Tamaas integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_surface_generation():
    """Test surface generation functionality"""
    print("\n" + "=" * 60)
    print("Testing Surface Generation")
    print("=" * 60)

    try:
        from surface.surface_generator import SurfaceGenerator

        print("✓ Surface generator imported successfully")

        # Create generator
        generator = SurfaceGenerator()
        print("✓ Surface generator created")

        # Test Tamaas status
        tamaas_status = generator.get_tamaas_status()
        print(f"  Tamaas status: {tamaas_status['installation_status']}")

        # Test fractal surface generation
        print("\nTesting fractal surface generation...")
        params = {
            'nx': 128,
            'ny': 128,
            'Lx': 1e-3,
            'Ly': 1e-3,
            'hurst': 0.8,
            'rms_height': 1e-6,
            'seed': 42
        }

        surface = generator.generate_fractal_surface(params)

        if surface is not None:
            print(f"✓ Fractal surface generated: {surface.shape}")
            print(f"  RMS height: {np.sqrt(np.mean(surface**2)):.2e} m")
            print(f"  Tamaas used: {generator.surface_data['tamaas_used']}")
        else:
            print("✗ Fractal surface generation failed")
            return False

        # Test Gaussian surface generation
        print("\nTesting Gaussian surface generation...")
        params_gaussian = {
            'nx': 128,
            'ny': 128,
            'rms_height': 0.5e-6,
            'correlation_length': 50e-6,
            'seed': 42
        }

        surface_gaussian = generator.generate_gaussian_surface(params_gaussian)

        if surface_gaussian is not None:
            print(f"✓ Gaussian surface generated: {surface_gaussian.shape}")
            print(f"  RMS height: {np.sqrt(np.mean(surface_gaussian**2)):.2e} m")
        else:
            print("✗ Gaussian surface generation failed")
            return False

        # Test surface analysis
        print("\nTesting surface analysis...")
        analysis = generator.analyze_surface(surface)

        if analysis:
            print("✓ Surface analysis completed")
            print(f"  Statistics keys: {list(analysis['statistics'].keys())}")
            print(f"  PSD computed: {'power_spectral_density' in analysis}")
            print(f"  Profiles analyzed: {'profiles' in analysis}")
        else:
            print("✗ Surface analysis failed")
            return False

        return True

    except Exception as e:
        print(f"✗ Surface generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_solver_functionality():
    """Test solver functionality"""
    print("\n" + "=" * 60)
    print("Testing Solver Functionality")
    print("=" * 60)

    try:
        from solver.solver_manager import SolverManager

        print("✓ Solver manager imported successfully")

        # Create solver manager
        solver_manager = SolverManager()
        print("✓ Solver manager created")

        # Test Tamaas status
        tamaas_status = solver_manager.get_tamaas_status()
        print(f"  Tamaas status: {tamaas_status['installation_status']}")

        # Generate test surface
        print("\nGenerating test surface...")
        from surface.surface_generator import SurfaceGenerator
        gen = SurfaceGenerator()
        surface = gen.generate_fractal_surface({
            'nx': 64, 'ny': 64,
            'Lx': 1e-3, 'Ly': 1e-3,
            'hurst': 0.8,
            'rms_height': 1e-6
        })

        if surface is None:
            print("✗ Failed to generate test surface")
            return False

        print(f"✓ Test surface generated: {surface.shape}")

        # Prepare problem data
        problem_data = {
            'surface_topography': surface,
            'domain_size': (1e-3, 1e-3),
            'material': {
                'elastic_modulus': 200e9,
                'poisson_ratio': 0.3
            },
            'model': {
                'type': 'elastic'
            },
            'solver': {
                'type': 'polonsky_keer',
                'tolerance': 1e-4,
                'max_iterations': 100
            }
        }

        # Test synchronous solving
        print("\nTesting synchronous solver...")
        start_time = time.time()
        results = solver_manager.solve_contact_problem_sync(problem_data)
        solve_time = time.time() - start_time

        if results:
            print(f"✓ Solver completed in {solve_time:.2f} seconds")
            print(f"  Converged: {results.get('converged', False)}")
            print(f"  Iterations: {results.get('iterations', 0)}")
            print(f"  Total force: {results.get('total_force', 0):.2e} N")
            print(f"  Contact area: {results.get('contact_area', 0):.2e} m²")
            print(f"  Max pressure: {results.get('max_pressure', 0):.2e} Pa")
            print(f"  Tamaas used: {results.get('is_simulation', 'unknown')}")
        else:
            print("✗ Synchronous solver failed")
            return False

        # Test results analysis
        print("\nTesting results analysis...")
        analysis = solver_manager.analyze_results(results)

        if analysis:
            print("✓ Results analysis completed")
            print(f"  Pressure analysis: {'pressure' in analysis}")
            print(f"  Displacement analysis: {'displacement' in analysis}")
            print(f"  Gap analysis: {'gap' in analysis}")
            print(f"  Solver performance: {'solver_performance' in analysis}")
        else:
            print("✗ Results analysis failed")
            return False

        return True

    except Exception as e:
        print(f"✗ Solver test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simulation_module():
    """Test the simulation module functionality"""
    print("\n" + "=" * 60)
    print("Testing Simulation Module")
    print("=" * 60)

    try:
        import tamaas_simulation
        from tamaas_simulation.core import Material, ModelFactory
        from tamaas_simulation.surfaces import SurfaceGenerator, IsopowerlawSpectrum
        from tamaas_simulation.solvers import create_solver, PolonskyKeerSolver

        print("✓ Simulation module imported successfully")
        print(f"  Version: {tamaas_simulation.__version__}")

        # Test material creation
        material = Material(elastic_modulus=200e9, poisson_ratio=0.3)
        print(f"✓ Material created: E={material.elastic_modulus:.2e} Pa, ν={material.poisson_ratio}")

        # Test surface generation
        generator = SurfaceGenerator((64, 64), (1e-3, 1e-3), seed=42)
        spectrum = IsopowerlawSpectrum(0.8, 1e-6, 1e-6)
        surface = generator.generate_surface(spectrum)
        print(f"✓ Simulation surface generated: {surface.shape}")

        # Test model creation
        model = ModelFactory.create_model(
            'elastic', (64, 64), (1e-3, 1e-3), material
        )
        model.set_surface(surface)
        print(f"✓ Model created: {model.grid_size}")

        # Test solver creation
        solver = create_solver('polonsky_keer', model)
        print(f"✓ Solver created: {type(solver).__name__}")

        return True

    except Exception as e:
        print(f"✗ Simulation module test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_workflow():
    """Test complete workflow from surface generation to solving"""
    print("\n" + "=" * 60)
    print("Testing Complete Workflow")
    print("=" * 60)

    try:
        # Import modules
        from surface.surface_generator import SurfaceGenerator
        from solver.solver_manager import SolverManager

        print("✓ All modules imported successfully")

        # Step 1: Generate surface
        print("\nStep 1: Generating fractal surface...")
        surface_gen = SurfaceGenerator()
        surface = surface_gen.generate_fractal_surface({
            'nx': 64, 'ny': 64,
            'Lx': 1e-3, 'Ly': 1e-3,
            'hurst': 0.8,
            'rms_height': 1e-6,
            'seed': 123
        })

        if surface is None:
            print("✗ Surface generation failed")
            return False
        print(f"✓ Surface generated: {surface.shape}")

        # Step 2: Analyze surface
        print("\nStep 2: Analyzing surface...")
        analysis = surface_gen.analyze_surface(surface)
        if not analysis:
            print("✗ Surface analysis failed")
            return False
        print(f"✓ Surface analyzed: RMS height = {analysis['statistics']['rms_height']:.2e} m")

        # Step 3: Solve contact problem
        print("\nStep 3: Solving contact problem...")
        solver_manager = SolverManager()

        problem_data = {
            'surface_topography': surface,
            'domain_size': (1e-3, 1e-3),
            'material': {
                'elastic_modulus': 200e9,
                'poisson_ratio': 0.3
            },
            'displacement': 1e-7  # Apply small displacement
        }

        start_time = time.time()
        results = solver_manager.solve_contact_problem_sync(problem_data)
        total_time = time.time() - start_time

        if not results:
            print("✗ Contact solving failed")
            return False

        print(f"✓ Contact problem solved in {total_time:.2f} seconds")
        print(f"  Converged: {results.get('converged', False)}")
        print(f"  Total force: {results.get('total_force', 0):.2e} N")
        print(f"  Contact area ratio: {results.get('contact_area', 0) / (1e-3*1e-3):.2%}")

        # Step 4: Analyze results
        print("\nStep 4: Analyzing results...")
        results_analysis = solver_manager.analyze_results(results)
        if not results_analysis:
            print("✗ Results analysis failed")
            return False

        print(f"✓ Results analyzed:")
        print(f"  Mean pressure: {results_analysis['pressure']['mean']:.2e} Pa")
        print(f"  Max pressure: {results_analysis['pressure']['max']:.2e} Pa")

        return True

    except Exception as e:
        print(f"✗ Full workflow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("Starting Tamaas Integration Tests")
    print(f"Python version: {sys.version}")
    print(f"NumPy version: {np.__version__}")

    tests = [
        ("Tamaas Import", test_tamaas_import),
        ("Surface Generation", test_surface_generation),
        ("Solver Functionality", test_solver_functionality),
        ("Simulation Module", test_simulation_module),
        ("Full Workflow", test_full_workflow),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            success = test_func()
            results.append((test_name, success))
            print(f"\n{test_name}: {'PASSED' if success else 'FAILED'}")
        except Exception as e:
            print(f"\n{test_name}: FAILED with exception: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:<25} {status}")

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Tamaas integration is working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Please check the output above for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())