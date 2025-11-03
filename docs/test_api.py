"""
Quick API Test Script
Tests the health endpoints and basic functionality
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"
CLIENT_ID = 1  # Change this to match your client ID


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_root():
    """Test root endpoint"""
    print_section("Testing Root Endpoint")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    return response.status_code == 200


def test_health():
    """Test health check endpoint"""
    print_section("Testing Health Check")
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, default=str))
    return response.status_code == 200


def test_preflight(client_id):
    """Test preflight check endpoint"""
    print_section(f"Testing Preflight Check (Client ID: {client_id})")
    response = requests.post(f"{BASE_URL}/api/v1/health/preflight/{client_id}")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(json.dumps(data, indent=2))

    # Print summary
    print("\n📊 SUMMARY:")
    print(f"  Ready to Send: {data.get('ready_to_send')}")
    print(f"  Overall Status: {data.get('overall_status')}")
    print(f"\n  Checks Passed: {sum(1 for c in data.get('checks', []) if c['status'] == 'pass')}/{len(data.get('checks', []))}")

    if data.get('quick_fixes'):
        print(f"\n  ⚠️ Quick Fixes Needed:")
        for fix in data['quick_fixes']:
            print(f"    - {fix}")

    return response.status_code == 200


def test_stats(client_id):
    """Test email stats endpoint"""
    print_section(f"Testing Email Stats (Client ID: {client_id})")
    response = requests.get(f"{BASE_URL}/api/v1/health/stats/{client_id}")
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2))

        # Print formatted stats
        print("\n📊 EMAIL STATISTICS:")
        print(f"  Total Emails: {data['total_emails']}")
        print(f"  Pending: {data['pending']}")
        print(f"  Sent: {data['sent']}")
        print(f"  Replied: {data['replied']}")
        print(f"  Failed: {data['failed']}")
        print(f"  Follow-ups Sent: {data['follow_ups_sent']}")
        print(f"  Reply Rate: {data['reply_rate']}%")
    else:
        print(f"Error: {response.text}")

    return response.status_code == 200


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("  FastAPI Health & Validation Tests")
    print("=" * 60)
    print(f"  Base URL: {BASE_URL}")
    print(f"  Client ID: {CLIENT_ID}")
    print(f"  Time: {datetime.now()}")
    print("=" * 60)

    results = []

    try:
        # Test root
        results.append(("Root Endpoint", test_root()))

        # Test health
        results.append(("Health Check", test_health()))

        # Test preflight
        results.append(("Preflight Check", test_preflight(CLIENT_ID)))

        # Test stats
        results.append(("Email Stats", test_stats(CLIENT_ID)))

    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API server")
        print("   Make sure the server is running:")
        print("   python -m uvicorn app.main:app --reload")
        return

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return

    # Print final results
    print_section("Test Results Summary")
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} - {test_name}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("  ✅ ALL TESTS PASSED!")
    else:
        print("  ❌ SOME TESTS FAILED")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
