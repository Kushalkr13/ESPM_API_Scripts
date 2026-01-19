"""
ENERGY STAR Portfolio Manager - Property Creator 
"""

import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import time
import getpass

print("="*70)
print("ESPM Property Creator - TEST Environment (FIXED)")
print("="*70)

# Get credentials
print("\nEnter your Portfolio Manager credentials:")
username = input("Username: ").strip()
password = getpass.getpass("Password (hidden): ")

# Configuration
base_url = "https://portfoliomanager.energystar.gov/wstest"
auth = HTTPBasicAuth(username, password)
headers = {
    'Content-Type': 'application/xml',
    'Accept': 'application/xml'
}

# STEP 0: Get Account ID
print("\n" + "="*70)
print(" STEP 0: Getting Account Information")
print("="*70)

try:
    response = requests.get(
        f"{base_url}/account",
        auth=auth,
        headers={'Accept': 'application/xml'},
        timeout=30
    )
    
    if response.status_code == 200:
        root = ET.fromstring(response.content)
        account_id = root.find('.//id').text
        print(f" Authentication Successful!")
        print(f"   Account ID: {account_id}")
        print(f"   Username: {username}")
    else:
        print(f" Authentication failed: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
        exit(1)
        
except Exception as e:
    print(f" Error getting account info: {e}")
    exit(1)

# STEP 1: Create Property
print("\n" + "="*70)
print(" STEP 1: Creating Property")
print("="*70)

property_name = f"API Test Building {datetime.now().strftime('%Y%m%d_%H%M%S')}"

property_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<property>
    <name>{property_name}</name>
    <constructionStatus>Existing</constructionStatus>
    <primaryFunction>Office</primaryFunction>
    <grossFloorArea units="Square Feet">
        <value>50000</value>
    </grossFloorArea>
    <yearBuilt>2010</yearBuilt>
    <address address1="123 Energy Street" city="Washington" state="DC" postalCode="20001" country="US"/>
    <numberOfBuildings>1</numberOfBuildings>
    <isFederalProperty>false</isFederalProperty>
    <occupancyPercentage>95</occupancyPercentage>
</property>"""

try:
    response = requests.post(
        f"{base_url}/account/{account_id}/property",
        auth=auth,
        headers=headers,
        data=property_xml,
        timeout=30
    )
    
    if response.status_code == 201:
        location = response.headers.get('Location', '')
        if location:
            property_id = location.split('/')[-1]
        else:
            try:
                root = ET.fromstring(response.content)
                property_id = root.find('.//id')
                if property_id is not None:
                    property_id = property_id.text
                else:
                    property_id = root.find('.//propertyId')
                    if property_id is not None:
                        property_id = property_id.text
                    else:
                        print(f"  Property created but couldn't extract ID")
                        print(f"   Response: {response.text[:500]}")
                        exit(1)
            except Exception as e:
                print(f"  Property created but couldn't parse response: {e}")
                print(f"   Response: {response.text[:500]}")
                exit(1)
        
        print(f" Property Created Successfully!")
        print(f"   Property Name: {property_name}")
        print(f"   Property ID: {property_id}")
    else:
        print(f" Failed to create property")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text}")
        exit(1)
    
    # STEP 2: Create Electric Meter with CORRECT first bill date
    print("\n" + "="*70)
    print(" STEP 2: Creating Electric Meter")
    print("="*70)

    # Calculate actual date range for consumption data
    from dateutil.relativedelta import relativedelta  # Add this import at top of file

    end_date = datetime.now().replace(day=1)
    months_of_data = 12

    # FIXED: Use relativedelta for accurate month calculation
    first_data_month = end_date - relativedelta(months=months_of_data)
    first_bill_date = first_data_month.strftime('%Y-%m-%d')

    print(f" Data range: {first_bill_date} to {end_date.strftime('%Y-%m-%d')}")
    print(f"   Setting meter firstBillDate to match data start: {first_bill_date}")

    meter_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
    <meter>
        <type>Electric</type>
        <name>Main Electric Meter</name>
        <metered>true</metered>
        <unitOfMeasure>kWh (thousand Watt-hours)</unitOfMeasure>
        <firstBillDate>{first_bill_date}</firstBillDate>
        <inUse>true</inUse>
    </meter>"""

    response = requests.post(
        f"{base_url}/property/{property_id}/meter",
        auth=auth,
        headers=headers,
        data=meter_xml,
        timeout=30
    )
    
    if response.status_code == 201:
        location = response.headers.get('Location', '')
        if location:
            meter_id = location.split('/')[-1]
        else:
            try:
                root = ET.fromstring(response.content)
                meter_id_elem = root.find('.//id')
                if meter_id_elem is not None:
                    meter_id = meter_id_elem.text
                else:
                    meter_id_elem = root.find('.//meterId')
                    meter_id = meter_id_elem.text if meter_id_elem is not None else None
            except:
                meter_id = None
        
        if meter_id:
            print(f"   Electric Meter Created!")
            print(f"   Meter ID: {meter_id}")
            print(f"   No date gap - meter firstBillDate matches data!")
        else:
            print(f"  Meter created but couldn't extract ID")
            print(f"   Response: {response.text[:300]}")
            meter_id = None
    else:
        print(f" Failed to create meter")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text[:300]}")
        meter_id = None
    
    # STEP 3: Add Consumption Data
    if meter_id:
        print("\n" + "="*70)
        print(" STEP 3: Adding 12 Months of Consumption Data")
        print("="*70)
        
        success_count = 0
        current_month = end_date
        
        for i in range(months_of_data):
            # Move back one month at a time
            month_start = current_month - relativedelta(months=i+1)
            # End date is the day before the next month starts
            month_end = current_month - relativedelta(months=i) - timedelta(days=1)
            
            # Generate realistic usage with seasonal variation
            base_usage = 25000
            seasonal = 1.0 + 0.3 * abs(((i - 6) / 6))
            usage = int(base_usage * seasonal)
            cost = round(usage * 0.12, 2)
            
            consumption_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
    <meterData>
        <meterConsumption>
            <startDate>{month_start.strftime('%Y-%m-%d')}</startDate>
            <endDate>{month_end.strftime('%Y-%m-%d')}</endDate>
            <usage>{usage}</usage>
            <cost>{cost}</cost>
        </meterConsumption>
    </meterData>"""
            
            response = requests.post(
                f"{base_url}/meter/{meter_id}/consumptionData",
                auth=auth,
                headers=headers,
                data=consumption_xml,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                success_count += 1
                print(f"    Month {i+1}/12: {month_start.strftime('%Y-%m')} - {usage:,} kWh - ${cost:,.2f}")
            else:
                print(f"    Month {i+1}/12: Failed (Status: {response.status_code})")
                print(f"      Response: {response.text[:200]}")
            
            time.sleep(0.3)
        
        print(f"\n Upload Complete: {success_count}/{months_of_data} months uploaded successfully")
        
        # STEP 4: Add Property Use Details (Required for ENERGY STAR Score)
        print("\n" + "="*70)
        print(" STEP 4: Adding Property Use Details")
        print("="*70)
        
        use_details_xml = """<?xml version="1.0" encoding="UTF-8"?>
<propertyUse>
    <name>Office</name>
    <useDetails>
        <totalGrossFloorArea>
            <value>50000</value>
            <units>Square Feet</units>
        </totalGrossFloorArea>
        <weeklyOperatingHours>50</weeklyOperatingHours>
        <numberOfWorkers>200</numberOfWorkers>
        <numberOfComputers>150</numberOfComputers>
        <percentOfficeCooled>100</percentOfficeCooled>
        <percentOfficeHeated>100</percentOfficeHeated>
    </useDetails>
</propertyUse>"""
        
        response = requests.post(
            f"{base_url}/property/{property_id}/propertyUse",
            auth=auth,
            headers=headers,
            data=use_details_xml,
            timeout=30
        )
        
        if response.status_code in [200, 201]:
            print(f" Property Use Details Added!")
            print(f"   This enables ENERGY STAR score calculation")
        else:
            print(f"  Failed to add use details: {response.status_code}")
            print(f"   Response: {response.text[:300]}")
    
    # Final Summary
    print("\n" + "="*70)
    print(" SETUP COMPLETE!")
    print("="*70)
    print(f"\n Summary:")
    print(f"   Account ID: {account_id}")
    print(f"   Property ID: {property_id}")
    print(f"   Property Name: {property_name}")
    if meter_id:
        print(f"   Electric Meter ID: {meter_id}")
        print(f"   First Bill Date: {first_bill_date}")
        print(f"   Data Uploaded: {success_count}/{months_of_data} months")
        print(f"   NO DATE GAPS - Metrics ready to calculate!")
    
    print(f"\n View in Web UI:")
    print(f"   https://portfoliomanager.energystar.gov/pmtest/pm/property/{property_id}/summary")
    
    print(f"\n Next Steps:")
    print(f"   1. Wait 1-4 hours for initial metrics to calculate")
    print(f"   2. Verify no date gap warnings in Energy tab")
    print(f"   3. Check metrics using API:")
    print(f"      GET {base_url}/property/{property_id}/metrics")
    print(f"   4. ENERGY STAR score may take 24-48 hours")
    
    print(f"\n API Testing Commands:")
    print(f"   # Check property details")
    print(f"   GET {base_url}/property/{property_id}")
    print(f"   # List meters")
    print(f"   GET {base_url}/property/{property_id}/meter/list")
    print(f"   # Get consumption")
    print(f"   GET {base_url}/meter/{meter_id}/consumptionData")
    print(f"   # Get metrics")
    print(f"   GET {base_url}/property/{property_id}/metrics")
    
    print("\n" + "="*70)
    print(" Success! Your test property is ready with NO DATE GAPS!")
    print("="*70)
    
except requests.exceptions.RequestException as e:
    print(f"\n Network Error: {e}")
except Exception as e:
    print(f"\n Unexpected Error: {e}")
    import traceback
    traceback.print_exc()

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*70)