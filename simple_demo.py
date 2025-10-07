#!/usr/bin/env python3
"""
Tamaas GUI 简洁功能演示
"""

import sys
import os
import numpy as np
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def test_tamaas_integration():
    """测试Tamaas集成"""
    print("1. Tamaas集成测试")
    print("-" * 30)

    try:
        from core.tamaas_integration import get_tamaas_info
        info = get_tamaas_info()
        print(f"安装状态: {info['installation_status']}")
        print(f"版本: {info['version']}")
        print(f"功能数量: {len(info['features'])}")
        print("Tamaas集成: 正常")
        return True
    except Exception as e:
        print(f"Tamaas集成失败: {e}")
        return False


def test_surface_generation():
    """测试表面生成"""
    print("\n2. 表面生成测试")
    print("-" * 30)

    try:
        from surface.surface_generator import SurfaceGenerator
        generator = SurfaceGenerator()
        print("创建表面生成器: 成功")

        # 生成分形表面
        params = {
            'nx': 64, 'ny': 64,
            'hurst': 0.8,
            'rms_height': 1e-6,
            'seed': 42
        }

        surface = generator.generate_fractal_surface(params)
        if surface is not None:
            print(f"分形表面生成: 成功 {surface.shape}")
            rms = np.sqrt(np.mean(surface**2))
            print(f"RMS高度: {rms:.2e} m")
            return True
        else:
            print("分形表面生成: 失败")
            return False
    except Exception as e:
        print(f"表面生成测试失败: {e}")
        return False


def test_solver():
    """测试求解器"""
    print("\n3. 求解器测试")
    print("-" * 30)

    try:
        from solver.solver_manager import SolverManager
        solver_manager = SolverManager()
        print("创建求解器管理器: 成功")

        # 创建测试数据
        surface = np.random.randn(32, 32) * 1e-6
        problem_data = {
            'surface_topography': surface,
            'domain_size': (1e-3, 1e-3),
            'material': {
                'elastic_modulus': 200e9,
                'poisson_ratio': 0.3
            },
            'displacement': 1e-8
        }

        results = solver_manager.solve_contact_problem_sync(problem_data)
        if results:
            print(f"接触求解: 成功")
            print(f"收敛状态: {results.get('converged', False)}")
            print(f"迭代次数: {results.get('iterations', 0)}")
            return True
        else:
            print("接触求解: 失败")
            return False
    except Exception as e:
        print(f"求解器测试失败: {e}")
        return False


def test_simulation_module():
    """测试仿真模块"""
    print("\n4. 仿真模块测试")
    print("-" * 30)

    try:
        import tamaas_simulation
        print(f"仿真模块版本: {tamaas_simulation.__version__}")

        from tamaas_simulation.core import Material, ModelFactory
        from tamaas_simulation.surfaces import SurfaceGenerator, IsopowerlawSpectrum
        from tamaas_simulation.solvers import create_solver

        # 材料测试
        material = Material(200e9, 0.3)
        print(f"材料创建: 成功")

        # 模型测试
        model = ModelFactory.create_model('elastic', (32, 32), (1e-3, 1e-3), material)
        print(f"模型创建: 成功")

        # 表面生成测试
        generator = SurfaceGenerator((32, 32), (1e-3, 1e-3))
        spectrum = IsopowerlawSpectrum(0.8, 1e-6, 1e-6)
        surface = generator.generate_surface(spectrum)
        print(f"表面生成: 成功")

        # 求解器测试
        solver = create_solver('polonsky_keer', model)
        print(f"求解器创建: 成功")

        return True
    except Exception as e:
        print(f"仿真模块测试失败: {e}")
        return False


def test_gui_components():
    """测试GUI组件"""
    print("\n5. GUI组件测试")
    print("-" * 30)

    try:
        from PyQt5.QtWidgets import QApplication
        print("PyQt5: 可用")

        from ui.main_window import TamaasMainWindow
        app = QApplication([])
        window = TamaasMainWindow()
        print("主窗口创建: 成功")

        # 测试项目管理器
        project_info = window.project_manager.get_project_info()
        print(f"项目管理器: 成功")

        # 测试求解器管理器
        solver_info = window.solver_manager.get_tamaas_status()
        print(f"求解器管理器: 成功")

        print("GUI组件: 全部正常")
        return True
    except Exception as e:
        print(f"GUI组件测试失败: {e}")
        return False


def demonstrate_workflow():
    """演示完整工作流程"""
    print("\n6. 完整工作流程演示")
    print("-" * 30)

    workflow_steps = [
        "1. 创建项目",
        "2. 设置材料属性",
        "3. 生成表面",
        "4. 配置求解器",
        "5. 运行计算",
        "6. 分析结果",
        "7. 导出数据"
    ]

    for step in workflow_steps:
        print(step)

    try:
        # 模拟完整工作流程
        from surface.surface_generator import SurfaceGenerator
        from solver.solver_manager import SolverManager

        print("\n开始模拟工作流程...")

        # 1. 生成表面
        print("步骤3: 生成表面...")
        generator = SurfaceGenerator()
        surface = generator.generate_fractal_surface({
            'nx': 64, 'ny': 64,
            'hurst': 0.8,
            'rms_height': 1e-6
        })

        if surface is not None:
            print("表面生成: 成功")

            # 2. 运行求解
            print("步骤5: 运行求解...")
            solver_manager = SolverManager()
            results = solver_manager.solve_contact_problem_sync({
                'surface_topography': surface,
                'domain_size': (1e-3, 1e-3),
                'material': {
                    'elastic_modulus': 200e9,
                    'poisson_ratio': 0.3
                }
            })

            if results:
                print("求解完成: 成功")
                print("步骤6: 分析结果...")
                print(f"总力: {results.get('total_force', 0):.2e} N")
                print(f"接触面积: {results.get('contact_area', 0):.2e} m^2")
                print("工作流程: 完成")
                return True

        print("工作流程: 失败")
        return False

    except Exception as e:
        print(f"工作流程演示失败: {e}")
        return False


def main():
    """主演示函数"""
    print("Tamaas GUI 功能演示")
    print("=" * 50)
    print(f"Python版本: {sys.version.split()[0]}")
    print(f"工作目录: {os.getcwd()}")

    tests = [
        ("Tamaas集成", test_tamaas_integration),
        ("表面生成", test_surface_generation),
        ("求解器", test_solver),
        ("仿真模块", test_simulation_module),
        ("GUI组件", test_gui_components),
        ("工作流程", demonstrate_workflow)
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"{test_name}: 异常 - {e}")
            results.append((test_name, False))

    # 显示结果
    print("\n" + "=" * 50)
    print("测试结果总结")
    print("=" * 50)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name:<20} {status}")
        if result:
            passed += 1

    print(f"\n结果: {passed}/{total} 测试通过")

    if passed == total:
        print("\n所有功能正常! Tamaas GUI 已准备就绪。")
        print("\n使用方法:")
        print("1. 启动GUI: python main.py")
        print("2. 或者运行测试: python test_simple.py")
    else:
        print(f"\n{total-passed} 项测试失败，请检查相关功能。")

    return passed == total


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n程序异常: {e}")
        sys.exit(1)