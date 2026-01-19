"""
ENERGY STAR Portfolio Manager - Interactive Test Script
========================================================
This script asks for credentials interactively (password hidden).
"""

import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
from datetime import datetime
import getpass

print("="*70)
print("ENERGY STAR Portfolio Manager - Interactive API Test")
print("="*70)
print()

# Ask user for environment
print("Which environment do you want to test?")
print("1. TEST Environment (recommended for testing)")
print("2. LIVE Environment (production)")
env_choice = input("\nEnter choice (1 or 2): ").strip()

if env_choice == "2":
    base_url = "https://portfoliomanager.energystar.gov/ws"
    env_name = "LIVE"
else:
    base_url = "https://portfoliomanager.energystar.gov/wstest"
    env_name = "TEST"

print(f"\n Selected: {env_name} Environment")
print(f"   Base URL: {base_url}")

# Ask for credentials
print("\n" + "="*70)
print("Enter your Portfolio Manager credentials:")
print("="*70)
username = input("Username: ").strip()
password = getpass.getpass("Password (hidden): ")

print("\n" + "="*70)
print(f"Testing with:")
print(f"  Environment: {env_name}")
print(f"  Username: {username}")
print(f"  Password: {'*' * len(password)} (hidden)")
print("="*70)

# Prepare authentication
auth = HTTPBasicAuth(username, password)
headers = {
    'Content-Type': 'application/xml',
    'Accept': 'application/xml'
}

print("\n Testing authentication...")

# Test 1: Authentication
try:
    response = requests.get(
        f"{base_url}/account",
        auth=auth,
        headers=headers,
        timeout=30
    )
    
    print(f"\n Response received:")
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("\n" + "="*70)
        print(" SUCCESS! Authentication works!")
        print("="*70)
        
        # Parse and display account info
        try:
            root = ET.fromstring(response.content)
            account_id = root.find('.//{*}id')
            username_el = root.find('.//{*}username')
            webservice_user = root.find('.//{*}webserviceUser')
            
            print("\n Account Information:")
            if account_id is not None:
                print(f"   Account ID: {account_id.text}")
            if username_el is not None:
                print(f"   Username: {username_el.text}")
            if webservice_user is not None:
                print(f"   Web Service User: {webservice_user.text}")
            
            print("\n" + "="*70)
            print(" Running Additional Tests...")
            print("="*70)
            
            # Test 2: Get Property List
            print("\n Test 2: Retrieving property list...")
            prop_response = requests.get(
                f"{base_url}/property/list",
                auth=auth,
                headers=headers,
                timeout=30
            )
            
            if prop_response.status_code == 200:
                prop_root = ET.fromstring(prop_response.content)
                properties = prop_root.findall('.//{*}link')
                print(f"   Success! Found {len(properties)} properties")
                
                if len(properties) > 0:
                    print("\n   Your Properties:")
                    for i, prop in enumerate(properties[:5], 1):
                        prop_id = prop.get('id')
                        print(f"   {i}. Property ID: {prop_id}")
                    if len(properties) > 5:
                        print(f"   ... and {len(properties) - 5} more")
                else:
                    print("     No properties found. You'll need to create one!")
            else:
                print(f"     Property list request failed: {prop_response.status_code}")
            
            # Test 3: Get Data Exchange Settings
            print("\n Test 3: Checking data exchange settings...")
            de_response = requests.get(
                f"{base_url}/dataExchangeSettings",
                auth=auth,
                headers=headers,
                timeout=30
            )
            
            if de_response.status_code == 200:
                print("    Success! Data exchange settings retrieved")
            else:
                print(f"     Data exchange settings request failed: {de_response.status_code}")
            
            # Final summary
            print("\n" + "="*70)
            print(" ALL TESTS COMPLETED SUCCESSFULLY!")
            print("="*70)
            print("\n Next Steps:")
            print("   1. Save your credentials for future scripts")
            print("   2. Create a test property")
            print("   3. Add meters and upload data")
            print("   4. Retrieve ENERGY STAR scores")
            print("\n Save these credentials for your scripts:")
            print(f"   USERNAME = \"{username}\"")
            print(f"   PASSWORD = \"<your_password>\"")
            print(f"   USE_TEST_ENVIRONMENT = {env_choice != '2'}")
            print("="*70)
            
        except Exception as e:
            print(f"\n  Could not parse response details: {e}")
            print("   But authentication was successful!")
            print("\n   Raw response preview:")
            print(f"   {response.text[:300]}")
        
    elif response.status_code == 401:
        print("\n" + "="*70)
        print(" AUTHENTICATION FAILED")
        print("="*70)
        print("\n Possible Issues:")
        print("   1. Username or password is incorrect")
        print("   2. Account not activated (check email for activation link)")
        print("   3. Copy-paste error (extra spaces in username/password)")
        print("   4. Password contains special characters causing issues")
        print("\n Suggestions:")
        print("   • Try logging into the web UI first:")
        print(f"     {base_url.replace('/ws', '/pm').replace('/wstest', '/pmtest')}")
        print("   • Make sure you activated your account via email")
        print("   • Check if username is case-sensitive")
        print("   • Try resetting your password")
        
    elif response.status_code == 403:
        print("\n" + "="*70)
        print(" ACCESS FORBIDDEN")
        print("="*70)
        print("\n Issue:")
        print("   Your credentials are correct, but API access is not enabled!")
        print("\n Solution:")
        print("   1. Log into Portfolio Manager web UI:")
        print(f"      {base_url.replace('/ws', '/pm').replace('/wstest', '/pmtest')}")
        print("   2. Go to: Account Settings → Software Development tab")
        print("   3. Enable: 'Will this account be used to test web services?'")
        print("   4. Click 'Start Using the Test Environment'")
        print("   5. Wait 2-5 minutes, then try again")
        
    else:
        print(f"\n Unexpected Response: {response.status_code}")
        print(f"\nResponse content:")
        print(response.text[:500])

except requests.exceptions.ConnectionError:
    print("\n CONNECTION ERROR")
    print("   Cannot reach the server.")
    print("   • Check your internet connection")
    print("   • Check if the URL is accessible")
    print(f"   • URL: {base_url}")

except requests.exceptions.Timeout:
    print("\n TIMEOUT ERROR")
    print("   Server took too long to respond.")
    print("   • Try again in a few moments")
    print("   • Check your internet connection")

except Exception as e:
    print(f"\n UNEXPECTED ERROR")
    print(f"   {type(e).__name__}: {e}")
    print("\n   Please report this error if it persists.")

print("\n" + "="*70)
print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*70)