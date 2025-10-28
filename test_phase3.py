"""
Test Script for Phase 3 - Email Management API
Run this after starting the API server with: python -m uvicorn app.main:app --reload
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# Test configuration
CLIENT_ID = 1  # Change to your client ID


def test_list_emails():
    """Test listing emails with pagination"""
    print("\n=== Testing List Emails ===")
    
    # Get all emails
    response = requests.get(f"{BASE_URL}/emails", params={"client_id": CLIENT_ID, "limit": 20})
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        emails = response.json()
        print(f"Total emails retrieved: {len(emails)}")
        if emails:
            print(f"First email ID: {emails[0]['id']}")
            print(f"Subject: {emails[0]['subject']}")
    else:
        print(f"Error: {response.text}")


def test_filter_by_status():
    """Test filtering emails by status"""
    print("\n=== Testing Filter by Status ===")
    
    response = requests.get(f"{BASE_URL}/emails", params={"client_id": CLIENT_ID, "status": "pending"})
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        emails = response.json()
        print(f"Pending emails: {len(emails)}")
    else:
        print(f"Error: {response.text}")


def test_get_email_stats():
    """Test getting email statistics"""
    print("\n=== Testing Email Stats ===")
    
    response = requests.get(f"{BASE_URL}/emails/stats", params={"client_id": CLIENT_ID})
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        stats = response.json()
        print(json.dumps(stats, indent=2))
    else:
        print(f"Error: {response.text}")


def test_get_single_email(email_id):
    """Test getting a single email"""
    print(f"\n=== Testing Get Single Email (ID: {email_id}) ===")
    
    response = requests.get(f"{BASE_URL}/emails/{email_id}", params={"client_id": CLIENT_ID})
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        email = response.json()
        print(f"Subject: {email['subject']}")
        print(f"Status: {email['email_status']}")
        print(f"Body preview: {email['body'][:100]}...")
    else:
        print(f"Error: {response.text}")


def test_regenerate_email(email_id):
    """Test regenerating an email"""
    print(f"\n=== Testing Email Regeneration (ID: {email_id}) ===")
    
    response = requests.post(
        f"{BASE_URL}/emails/{email_id}/regenerate",
        params={"client_id": CLIENT_ID}
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Regenerated email ID: {result['email_id']}")
        print(f"Subject: {result['subject']}")
        print(f"Body preview: {result['body'][:100]}...")
        print(f"Generated at: {result['generated_at']}")
    else:
        print(f"Error: {response.text}")


def test_regenerate_with_new_subject(email_id, new_subject):
    """Test regenerating an email with new subject"""
    print(f"\n=== Testing Regeneration with New Subject (ID: {email_id}) ===")
    
    response = requests.post(
        f"{BASE_URL}/emails/{email_id}/regenerate",
        params={"client_id": CLIENT_ID, "new_subject": new_subject}
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"New subject: {result['subject']}")
        print(f"Body preview: {result['body'][:100]}...")
    else:
        print(f"Error: {response.text}")


def test_update_status(email_id, new_status):
    """Test updating email status"""
    print(f"\n=== Testing Update Status (ID: {email_id}, Status: {new_status}) ===")
    
    response = requests.patch(
        f"{BASE_URL}/emails/{email_id}/status",
        params={"client_id": CLIENT_ID, "status": new_status}
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        email = response.json()
        print(f"Updated status: {email['email_status']}")
    else:
        print(f"Error: {response.text}")


def test_delete_email(email_id):
    """Test deleting an email"""
    print(f"\n=== Testing Delete Email (ID: {email_id}) ===")
    
    response = requests.delete(
        f"{BASE_URL}/emails/{email_id}",
        params={"client_id": CLIENT_ID}
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Message: {result['message']}")
    else:
        print(f"Error: {response.text}")


def run_all_tests():
    """Run all Phase 3 tests"""
    print("=" * 60)
    print("PHASE 3 - EMAIL MANAGEMENT API TESTS")
    print("=" * 60)
    
    try:
        # Test basic listing and stats
        test_list_emails()
        test_filter_by_status()
        test_get_email_stats()
        
        # Get first email for further testing
        response = requests.get(f"{BASE_URL}/emails", params={"client_id": CLIENT_ID, "limit": 1})
        
        if response.status_code == 200 and response.json():
            email_id = response.json()[0]['id']
            
            # Test single email operations
            test_get_single_email(email_id)
            
            # Test regeneration (commented out to avoid using API credits)
            # test_regenerate_email(email_id)
            # test_regenerate_with_new_subject(email_id, "Testing New Subject")
            
            # Test status update
            test_update_status(email_id, "sent")
            
            # Reset status
            test_update_status(email_id, "pending")
            
            # Test deletion (commented out to preserve data)
            # test_delete_email(email_id)
            
        else:
            print("\nNo emails found for testing. Please generate some emails first.")
        
        print("\n" + "=" * 60)
        print("TESTS COMPLETED")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\nError: Could not connect to API server.")
        print("Please make sure the server is running: python -m uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\nError running tests: {e}")


if __name__ == "__main__":
    run_all_tests()
