#!/usr/bin/env python3
"""
Test script for Smart Eye Web Application
This script performs basic validation of the webapp components
"""

import os
import sys
import importlib.util


def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")

    try:
        import flask
        print("✓ Flask imported successfully")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False

    try:
        import flask_socketio
        print("✓ Flask-SocketIO imported successfully")
    except ImportError as e:
        print(f"✗ Flask-SocketIO import failed: {e}")
        return False

    try:
        import cv2
        print("✓ OpenCV imported successfully")
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False

    try:
        import numpy
        print("✓ NumPy imported successfully")
    except ImportError as e:
        print(f"✗ NumPy import failed: {e}")
        return False

    return True


def test_processors():
    """Test if processor modules can be imported"""
    print("\nTesting processor modules...")

    processors_dir = os.path.join(os.path.dirname(__file__), 'processors')
    sys.path.insert(0, processors_dir)

    processors = [
        'face_processor',
        'crowd_processor',
        'vehicle_processor',
        'anpr_processor',
        'weapon_processor'
    ]

    for processor in processors:
        try:
            spec = importlib.util.spec_from_file_location(
                processor,
                os.path.join(processors_dir, f"{processor}.py")
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            print(f"✓ {processor} imported successfully")
        except Exception as e:
            print(f"✗ {processor} import failed: {e}")

    return True


def test_file_structure():
    """Test if all required files exist"""
    print("\nTesting file structure...")

    required_files = [
        'app.py',
        'requirements.txt',
        'templates/index.html',
        'static/css/style.css',
        'static/js/app.js',
        'processors/__init__.py',
        'processors/face_processor.py',
        'processors/crowd_processor.py',
        'processors/vehicle_processor.py',
        'processors/anpr_processor.py',
        'processors/weapon_processor.py'
    ]

    webapp_dir = os.path.dirname(__file__)
    all_files_exist = True

    for file_path in required_files:
        full_path = os.path.join(webapp_dir, file_path)
        if os.path.exists(full_path):
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")
            all_files_exist = False

    # Check if uploads directory exists
    uploads_dir = os.path.join(webapp_dir, 'uploads')
    if os.path.exists(uploads_dir):
        print("✓ uploads/ directory exists")
    else:
        print("✗ uploads/ directory missing")
        all_files_exist = False

    return all_files_exist


def test_model_files():
    """Test if model files exist in parent directories"""
    print("\nTesting model files...")

    webapp_dir = os.path.dirname(__file__)
    parent_dir = os.path.dirname(webapp_dir)

    model_files = [
        'crowd-monitoring/partBmodel_best.pth.tar',
        'vehicle-monitoring/vehicle-detection-v3.pt',
        'face-dataset-generator/yolo11n.pt'
    ]

    for model_file in model_files:
        full_path = os.path.join(parent_dir, model_file)
        if os.path.exists(full_path):
            print(f"✓ {model_file} exists")
        else:
            print(f"⚠ {model_file} missing (functionality may be limited)")

    return True


def main():
    """Run all tests"""
    print("Smart Eye Web Application - Integration Test")
    print("=" * 50)

    tests = [
        test_file_structure,
        test_imports,
        test_processors,
        test_model_files
    ]

    all_passed = True
    for test in tests:
        try:
            result = test()
            all_passed = all_passed and result
        except Exception as e:
            print(f"Test failed with exception: {e}")
            all_passed = False

    print("\n" + "=" * 50)
    if all_passed:
        print("✓ All tests passed! The webapp should be ready to run.")
        print("\nTo start the application:")
        print("1. cd webapp")
        print("2. python app.py")
        print("3. Open http://localhost:5000 in your browser")
    else:
        print("✗ Some tests failed. Please check the issues above.")
        print("\nMake sure to install requirements:")
        print("pip install -r requirements.txt")

    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
