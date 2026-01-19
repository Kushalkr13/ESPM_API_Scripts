"""
ENERGY STAR Portfolio Manager - Credential Diagnostic Tool
===========================================================
This tool helps diagnose authentication issues.
"""

import requests
from requests.auth import HTTPBasicAuth
import getpass

print("="*70)
print("ESPM API - Credential Diagnostic Tool")
print("="*70)

# Get credentials securely
print("\nPlease enter your Portfolio Manager credentials:")
username = input("Username: ").strip()
password = getpass.getpass("Password: ")

print("\n" + "="*70)
print("TESTING CREDENTIALS")
print("="*70)

# Test both environments
environments = [
    ("TEST", "https://portfoliomanager.energystar.gov/wstest"),
    ("LIVE", "https://portfoliomanager.energystar.gov/ws")
]

for env_name, base_url in environments:
    print(f"\n Testing {env_name} Environment")
    print(f"   URL: {base_url}/account")
    print(f"   Username: {username}")
    
    auth = HTTPBasicAuth(username, password)
    headers = {
        'Accept': 'application/xml',
        'Content-Type': 'application/xml'
    }
    
    try:
        response = requests.get(
            f"{base_url}/account",
            auth=auth,
            headers=headers,
            timeout=30
        )
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"    SUCCESS! Credentials work in {env_name} environment")
            print(f"\n   Response Headers:")
            for key, value in response.headers.items():
                if key.lower() in ['content-type', 'server', 'date']:
                    print(f"      {key}: {value}")
            print(f"\n   Response Preview:")
            print(f"      {response.text[:200]}...")
            
        elif response.status_code == 401:
            print(f"    AUTHENTICATION FAILED")
            print(f"   Reason: Invalid credentials")
            
            # Check response for more details
            if response.text:
                print(f"\n   Server Response:")
                print(f"      {response.text[:300]}")
            
        elif response.status_code == 403:
            print(f"    ACCESS FORBIDDEN")
            print(f"   Reason: Account may not have API access enabled")
            
        else:
            print(f"     UNEXPECTED RESPONSE: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            
    except requests.exceptions.ConnectionError as e:
        print(f"    CONNECTION ERROR")
        print(f"   Cannot reach server. Check your internet connection.")
        
    except requests.exceptions.Timeout:
        print(f"    TIMEOUT")
        print(f"   Server took too long to respond")
        
    except Exception as e:
        print(f"    ERROR: {e}")

print("\n" + "="*70)
print("COMMON ISSUES & SOLUTIONS")
print("="*70)

print("""
1.  401 - Invalid Credentials
   Solutions:
   • Double-check username (case-sensitive!)
   • Double-check password (no extra spaces)
   • Try logging into the web UI first: https://portfoliomanager.energystar.gov/pmtest
   • Make sure you activated your account via email link
   • Check if you're using the right environment (TEST vs LIVE)

2.  Account Not Activated
   Solutions:
   • Check your email for activation link (including spam folder)
   • Click the activation link before using API
   • Wait a few minutes after activation

3.  API Access Not Enabled
   Solutions:
   • Log into Portfolio Manager web UI
   • Go to: Account Settings → Software Development tab
   • Enable "Will this account be used to test web services?"
   • Click "Start Using the Test Environment"

4.  Using Wrong Environment
   Solutions:
   • TEST account credentials only work with TEST environment
   • LIVE account credentials only work with LIVE environment
   • Create separate accounts for each if needed

5.  Special Characters in Password
   Solutions:
   • Some special characters may cause issues
   • Try resetting password to use only alphanumeric + basic symbols
   • Avoid: quotes, backslashes, spaces

6.  Account Locked
   Solutions:
   • Too many failed login attempts can lock your account
   • Wait 15-30 minutes and try again
   • Contact ESPM support if still locked
""")

print("\n" + "="*70)
print("NEXT STEPS")
print("="*70)

print("""
Based on the results above:

 If credentials worked:
   • Note which environment (TEST or LIVE) worked
   • Update your scripts with the correct environment setting
   • Continue to property creation step

 If credentials failed in both:
   • Try logging into web UI to verify credentials
   • Check if account is activated (email link)
   • Enable API access in Account Settings
   • Contact support if still failing

 Web UI Login URLs:
   • TEST: https://portfoliomanager.energystar.gov/pmtest
   • LIVE: https://portfoliomanager.energystar.gov/pm

 Support:
   • https://energystar.my.site.com/PortfolioManager/s/contactsupport
""")

print("="*70)