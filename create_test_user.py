"""
Create a test user for login
"""
import requests
import json

API_URL = "http://localhost:8000/api/v1"

def create_test_user():
    """Create a test user account"""
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123",
        "full_name": "Test User",
        "department": "Testing",
        "role": "analyst"
    }
    
    print("\n🔐 Creating test user...")
    print(f"Username: {user_data['username']}")
    print(f"Password: {user_data['password']}")
    print(f"Email: {user_data['email']}")
    
    try:
        response = requests.post(
            f"{API_URL}/auth/register",
            json=user_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            data = response.json()
            print("\n✅ User created successfully!")
            print(f"Access Token: {data['access_token'][:50]}...")
            print("\n📝 Login Credentials:")
            print(f"   Username: {user_data['username']}")
            print(f"   Password: {user_data['password']}")
            return True
        elif response.status_code == 400:
            error = response.json()
            print(f"\n⚠️  User might already exist: {error['detail']}")
            print("\n📝 Try logging in with:")
            print(f"   Username: {user_data['username']}")
            print(f"   Password: {user_data['password']}")
            return True
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to backend server")
        print("Make sure the backend is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False

def test_login():
    """Test login with the created user"""
    login_data = {
        "username": "testuser",
        "password": "test123"
    }
    
    print("\n🔑 Testing login...")
    
    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Login successful!")
            print(f"Token: {data['access_token'][:50]}...")
            return data['access_token']
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None

if __name__ == "__main__":
    print("="*50)
    print("  TEST USER CREATION SCRIPT")
    print("="*50)
    
    # Create test user
    if create_test_user():
        # Test login
        token = test_login()
        
        if token:
            print("\n" + "="*50)
            print("✅ SUCCESS! You can now login with:")
            print("="*50)
            print("Username: testuser")
            print("Password: test123")
            print("="*50)
            print("\nGo to: http://localhost:3000/login")
            print("And use the credentials above!")
    
    print("\n")
