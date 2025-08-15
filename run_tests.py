#!/usr/bin/env python3
"""
Test runner script for the project
"""
import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and print the result"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running {description}:")
        print(f"Return code: {e.returncode}")
        print(f"STDOUT: {e.stdout}")
        print(f"STDERR: {e.stderr}")
        return False

def main():
    """Main test runner function"""
    print("🚀 Starting comprehensive testing for the project...")
    
    # Check if we're in the right directory
    if not os.path.exists("main.py"):
        print("❌ Error: main.py not found. Please run this script from the project root.")
        sys.exit(1)
    
    # Install test dependencies
    print("\n📦 Installing test dependencies...")
    if not run_command("pip install -r requirements-test.txt", "Installing test dependencies"):
        print("❌ Failed to install test dependencies")
        sys.exit(1)
    
    # Run backend tests
    print("\n🐍 Running Python backend tests...")
    if not run_command("python -m pytest test_main.py test_routes.py -v", "Python backend tests"):
        print("❌ Backend tests failed")
        sys.exit(1)
    
    # Run tests with coverage
    print("\n📊 Running tests with coverage...")
    if not run_command("python -m pytest --cov=. --cov-report=html --cov-report=term-missing", "Tests with coverage"):
        print("❌ Coverage tests failed")
    
    # Check if Next.js frontend exists and run frontend tests
    if os.path.exists("querylens"):
        print("\n⚛️  Running Next.js frontend tests...")
        os.chdir("querylens")
        
        # Install frontend dependencies if needed
        if not os.path.exists("node_modules"):
            print("📦 Installing frontend dependencies...")
            if not run_command("npm install", "Installing frontend dependencies"):
                print("❌ Failed to install frontend dependencies")
                os.chdir("..")
                sys.exit(1)
        
        # Run frontend tests
        if not run_command("npm run lint", "Frontend linting"):
            print("⚠️  Frontend linting had issues")
        
        os.chdir("..")
    
    # Run integration tests
    print("\n🔗 Running integration tests...")
    if not run_command("python -m pytest -m integration -v", "Integration tests"):
        print("⚠️  Integration tests had issues")
    
    print("\n✅ Testing completed!")
    print("\n📁 Test reports generated:")
    print("   - HTML coverage report: htmlcov/index.html")
    print("   - Terminal coverage report: see above")
    
    print("\n🎯 Next steps:")
    print("   1. Review test results above")
    print("   2. Check coverage report at htmlcov/index.html")
    print("   3. Fix any failing tests")
    print("   4. Run specific test categories:")
    print("      - Unit tests: python -m pytest -m unit")
    print("      - Integration tests: python -m pytest -m integration")
    print("      - Fast tests only: python -m pytest -m 'not slow'")

if __name__ == "__main__":
    main()
