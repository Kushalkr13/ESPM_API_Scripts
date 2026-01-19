"""
ENERGY STAR Portfolio Manager - Meter Date Cleanup Tool (FIXED)
================================================================
Analyzes and fixes date mismatches between meter activation and consumption data.
FIXED: Correct XML structure - 'name' not 'n' tag.
"""

import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
from datetime import datetime
import getpass

print("="*70)
print("ESPM Meter Date Cleanup Tool")
print("="*70)

# Get credentials
username = input("Username: ").strip()
password = getpass.getpass("Password: ")

print("\nEnter the IDs from your existing property:")
property_id = input("Property ID: ").strip()
meter_id = input("Meter ID: ").strip()

# Configuration
base_url = "https://portfoliomanager.energystar.gov/wstest"
auth = HTTPBasicAuth(username, password)
headers = {
    'Content-Type': 'application/xml',
    'Accept': 'application/xml'
}

# STEP 1: Analyze Current Consumption Data
print("\n" + "="*70)
print(" STEP 1: Analyzing Current Consumption Data")
print("="*70)

try:
    response = requests.get(
        f"{base_url}/meter/{meter_id}/consumptionData",
        auth=auth,
        headers={'Accept': 'application/xml'},
        timeout=30
    )
    
    if response.status_code == 200:
        root = ET.fromstring(response.content)
        entries = []
        
        for entry in root.findall('.//meterConsumption'):
            start_date = entry.find('startDate').text
            end_date = entry.find('endDate').text
            usage = entry.find('usage').text
            entries.append({
                'start': start_date,
                'end': end_date,
                'usage': usage
            })
        
        if entries:
            entries.sort(key=lambda x: x['start'])
            earliest_start = entries[0]['start']
            latest_end = entries[-1]['end']
            
            print(f" Found {len(entries)} consumption entries")
            print(f" Current Data Range:")
            print(f"   Earliest Start Date: {earliest_start}")
            print(f"   Latest End Date: {latest_end}")
            
            print(f"\n All Entries (sorted by date):")
            for i, entry in enumerate(entries, 1):
                print(f"   {i}. {entry['start']} to {entry['end']} - {entry['usage']} kWh")
            
            # Check for gaps/overlaps
            print(f"\🔍 Checking for Date Issues:")
            issues = []
            for i in range(len(entries) - 1):
                current_end = datetime.strptime(entries[i]['end'], '%Y-%m-%d')
                next_start = datetime.strptime(entries[i+1]['start'], '%Y-%m-%d')
                gap = (next_start - current_end).days
                
                if gap > 1:
                    issues.append(f"     Gap of {gap} days between {entries[i]['end']} and {entries[i+1]['start']}")
                elif gap < 0:
                    issues.append(f"     Overlap between {entries[i]['end']} and {entries[i+1]['start']}")
            
            if issues:
                for issue in issues:
                    print(issue)
            else:
                print("    No gaps or overlaps found in consumption data")
            
        else:
            print("  No consumption data found")
            earliest_start = None
    else:
        print(f" Failed to get consumption data: {response.status_code}")
        print(f"   Response: {response.text[:300]}")
        earliest_start = None

except Exception as e:
    print(f" Error getting consumption data: {e}")
    earliest_start = None

# STEP 2: Check Current Meter Settings
print("\n" + "="*70)
print(" STEP 2: Checking Current Meter Settings")
print("="*70)

try:
    response = requests.get(
        f"{base_url}/meter/{meter_id}",
        auth=auth,
        headers={'Accept': 'application/xml'},
        timeout=30
    )
    
    if response.status_code == 200:
        root = ET.fromstring(response.content)
        
        # Extract all meter details we need to preserve
        meter_type = root.find('.//type').text
        meter_name = root.find('.//name').text
        metered = root.find('.//metered').text
        unit_of_measure = root.find('.//unitOfMeasure').text
        first_bill_date = root.find('.//firstBillDate').text
        in_use = root.find('.//inUse').text
        
        print(f"   Current 'Date Meter became Active': {first_bill_date}")
        
        if earliest_start:
            print(f"   Should be: {earliest_start}")
            
            if first_bill_date != earliest_start:
                print(f"  MISMATCH DETECTED!")
                
                # STEP 3: Fix the mismatch
                print("\n" + "="*70)
                print("🔧 STEP 3: Fix the Date Mismatch")
                print("="*70)
                
                confirm = input(f"Update meter firstBillDate to {earliest_start}? (yes/no): ").strip().lower()
                
                if confirm == 'yes':
                    # Create properly structured XML for meter update
                    # CRITICAL: Use 'name' not 'n' tag
                    update_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<meter>
    <type>{meter_type}</type>
    <name>{meter_name}</name>
    <metered>{metered}</metered>
    <unitOfMeasure>{unit_of_measure}</unitOfMeasure>
    <firstBillDate>{earliest_start}</firstBillDate>
    <inUse>{in_use}</inUse>
</meter>"""
                    
                    response = requests.put(
                        f"{base_url}/meter/{meter_id}",
                        auth=auth,
                        headers=headers,
                        data=update_xml,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        print(f" Meter Updated Successfully!")
                        print(f"   First Bill Date: {first_bill_date} → {earliest_start}")
                        print(f"\n Date mismatch fixed!")
                        print(f"   Wait 1-4 hours for metrics to recalculate")
                        print(f"   Check the Energy tab for any remaining warnings")
                    else:
                        print(f" Failed to update meter: {response.status_code}")
                        print(f"   Response: {response.text}")
                else:
                    print("   Skipped update")
            else:
                print(f"    Already aligned - no update needed!")
        else:
            print("   Cannot verify - no consumption data available")
    
    else:
        print(f" Failed to get meter details: {response.status_code}")
        print(f"   Response: {response.text[:300]}")

except Exception as e:
    print(f" Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*70)