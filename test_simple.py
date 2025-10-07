#!/usr/bin/env python3
"""
Simple test script for Tamaas integration
"""

import sys
import os
import numpy as np

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_basic_imports():
    """Test basic imports"""
    print("Testing basic imports...")

    try:
        import PyQt5
        print("  PyQt5: OK")
    except Exception as e:
        print(f"  PyQt5: FAILED - {e}")
        return False

    try:
        import numpy
        print("  NumPy: OK")
    except Exception as e:
        print(f"  NumPy: FAILED - {e}")
        return False

    try:
        import scipy
        print("  SciPy: OK")
    except Exception as e:
        print(f"  SciPy: FAILED - {e}")
        return False

    try:
        import matplotlib
        print("  Matplotlib: OK")
    except Exception as e:
        print(f"  Matplotlib: FAILED - {e}")
        return False

    try:
        import h5py
        print("  H5py: OK")
    except Exception as e:
        print(f"  H5py: FAILED - {e}")
        return False

    return True

def test_tamaas_simulation():
    """Test Tamaas simulation module"""
    print("\nTesting Tamaas simulation module...")

    try:
        import tamaas_simulation
        print(f"  tamaas_simulation: OK (v{tamaas_simulation.__version__})")
    except Exception as e:
        print(f"  tamaas_simulation: FAILED - {e}")
        return False

    try:
        from tamaas_simulation.core import Material
        material = Material(elastic_modulus=200e9, poisson_ratio=0.3)
        print(f"  Material creation: OK (E={material.elastic_modulus:.2e} Pa)")
    except Exception as e:
        print(f"  Material creation: FAILED - {e}")
        return False

    try:
        from tamaas_simulation.surfaces import SurfaceGenerator, IsopowerlawSpectrum
        generator = SurfaceGenerator((32, 32), (1e-3, 1e-3), seed=42)
        spectrum = IsopowerlawSpectrum(0.8, 1e-6, 1e-6)
        surface = generator.generate_surface(spectrum)
        print(f"  Surface generation: OK (shape={surface.shape})")
    except Exception as e:
        print(f"  Surface generation: FAILED - {e}")
        return False

    try:
        from tamaas_simulation.solvers import create_solver
        from tamaas_simulation.core import ModelFactory

        model = ModelFactory.create_model('elastic', (32, 32), (1e-3, 1e-3), material)
        model.set_surface(surface)
        solver = create_solver('polonsky_keer', model)
        print(f"  Solver creation: OK ({type(solver).__name__})")
    except Exception as e:
        print(f"  Solver creation: FAILED - {e}")
        return False

    return True

def test_gui_modules():
    """Test GUI modules"""
    print("\nTesting GUI modules...")

    try:
        from core.tamaas_integration import get_tamaas_info
        info = get_tamaas_info()
        print(f"  Tamaas integration: OK (status={info['installation_status']})")
    except Exception as e:
        print(f"  Tamaas integration: FAILED - {e}")
        return False

    try:
        from surface.surface_generator import SurfaceGenerator
        generator = SurfaceGenerator()
        print("  Surface generator: OK")
    except Exception as e:
        print(f"  Surface generator: FAILED - {e}")
        return False

    try:
        from solver.solver_manager import SolverManager
        solver_manager = SolverManager()
        print("  Solver manager: OK")
    except Exception as e:
        print(f"  Solver manager: FAILED - {e}")
        return False

    return True

def test_complete_workflow():
    """Test complete workflow"""
    print("\nTesting complete workflow...")

    try:
        from surface.surface_generator import SurfaceGenerator
        from solver.solver_manager import SolverManager

        # Generate surface
        generator = SurfaceGenerator()
        surface = generator.generate_fractal_surface({
            'nx': 32, 'ny': 32,
            'Lx': 1e-3, 'Ly': 1e-3,
            'hurst': 0.8,
            'rms_height': 1e-6,
            'seed': 42
        })

        if surface is None:
            print("  Surface generation: FAILED")
            return False
        print(f"  Surface generation: OK (shape={surface.shape})")

        # Solve contact problem
        solver_manager = SolverManager()
        problem_data = {
            'surface_topography': surface,
            'domain_size': (1e-3, 1e-3),
            'material': {
                'elastic_modulus': 200e9,
                'poisson_ratio': 0.3
            }
        }

        results = solver_manager.solve_contact_problem_sync(problem_data)
        if results is None:
            print("  Contact solving: FAILED")
            return False

        print(f"  Contact solving: OK (converged={results.get('converged', False)})")
        print(f"    Total force: {results.get('total_force', 0):.2e} N")
        print(f"    Contact area: {results.get('contact_area', 0):.2e} m^2")

        return True

    except Exception as e:
        print(f"  Complete workflow: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("Tamaas GUI Integration Test")
    print("=" * 50)

    tests = [
        ("Basic Imports", test_basic_imports),
        ("Tamaas Simulation", test_tamaas_simulation),
        ("GUI Modules", test_gui_modules),
        ("Complete Workflow", test_complete_workflow),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
            status = "PASS" if result else "FAIL"
            print(f"\n{test_name}: {status}")
        except Exception as e:
            print(f"\n{test_name}: FAIL - {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name:<20} {status}")

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("All tests passed! Integration is working correctly.")
        return 0
    else:
        print("Some tests failed. Check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())