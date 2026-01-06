#!/usr/bin/env python3
"""
Quick Production Validation Test
=================================
Validates all critical systems are working
"""

import sys
import requests
import json
from pathlib import Path

def test_app_running():
    """Test if app is running"""
    try:
        response = requests.get("http://localhost:8053", timeout=5)
        return response.status_code == 200
    except:
        return False

def test_health_endpoint():
    """Test health monitoring"""
    try:
        response = requests.get("http://localhost:8053/api/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def test_bot_system():
    """Test bot system import"""
    try:
        sys.path.insert(0, str(Path.cwd()))
        from src.bots.enhanced_bot_system import bot_manager, IronCondorBot
        return True
    except Exception as e:
        print(f"Bot system error: {e}")
        return False

def test_error_handling():
    """Test error handling system"""
    try:
        from src.utils.production_error_handling import (
            error_handler, health_checker, CircuitBreaker
        )
        return True
    except Exception as e:
        print(f"Error handling error: {e}")
        return False

def main():
    print("🧪 Running Production Validation Tests")
    print("=" * 60)
    
    tests = [
        ("App Running", test_app_running),
        ("Health Endpoint", test_health_endpoint),
        ("Bot System", test_bot_system),
        ("Error Handling", test_error_handling)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            status = "✅ PASS" if result else "❌ FAIL"
            results.append((name, result))
            print(f"  {status}: {name}")
        except Exception as e:
            results.append((name, False))
            print(f"  ❌ ERROR: {name} - {e}")
    
    print("\n" + "=" * 60)
    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
