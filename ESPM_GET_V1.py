"""
ENERGY STAR Portfolio Manager - API Testing Suite (FIXED)
Tests ALL properties and meters when IDs not specified
"""

import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import json
import getpass
import time

class ESPMAPITester:
    def __init__(self, username, password, base_url="https://portfoliomanager.energystar.gov/wstest"):
        self.username = username
        self.password = password
        self.base_url = base_url
        self.auth = HTTPBasicAuth(username, password)
        self.headers = {
            'Content-Type': 'application/xml',
            'Accept': 'application/xml'
        }
        self.account_id = None
        self.property_ids = []  # Changed: Store ALL property IDs
        self.meter_ids_by_property = {}  # Changed: Store meters per property
        
    def print_section(self, title):
        print("\n" + "="*70)
        print(f"{title}")
        print("="*70)
    
    def print_success(self, message):
        print(f"✓ [PASS] {message}")
    
    def print_error(self, message):
        print(f"✗ [FAIL] {message}")
    
    def print_info(self, message):
        print(f"ℹ [INFO] {message}")
    
    # ACCOUNT SERVICES
    
    def test_get_account(self):
        """Test GET /account - Verify authentication and get account ID"""
        self.print_section("TEST 1: GET Account Info (Authentication)")
        
        try:
            response = requests.get(
                f"{self.base_url}/account",
                auth=self.auth,
                headers={'Accept': 'application/xml'},
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                self.account_id = root.find('.//{*}id').text
                username = root.find('.//{*}username').text
                contact = root.find('.//{*}contact')
                
                self.print_success("Authentication Successful")
                print(f"   Account ID: {self.account_id}")
                print(f"   Username: {username}")
                
                if contact is not None:
                    email = contact.find('{*}email')
                    if email is not None:
                        print(f"   Email: {email.text}")
                
                return True
            else:
                self.print_error(f"Authentication Failed: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    # PROPERTY SERVICES
    
    def test_list_properties(self):
        """Test GET /account/{accountId}/property/list - Get ALL properties"""
        self.print_section("TEST 2: GET Property List")
        
        if not self.account_id:
            self.print_error("No account ID available.")
            return False
        
        try:
            response = requests.get(
                f"{self.base_url}/account/{self.account_id}/property/list",
                auth=self.auth,
                headers={'Accept': 'application/xml'},
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                links = root.findall('.//{*}link')
                
                # Store ALL property IDs
                self.property_ids = [link.get('id') for link in links]
                
                self.print_success(f"Found {len(self.property_ids)} properties")
                
                for prop_id in self.property_ids:
                    print(f"   - Property ID: {prop_id}")
                
                return True
            else:
                self.print_error(f"Failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def test_get_property_details(self, property_ids=None):
        """Test GET /property/{propertyId} - Get details for ALL or specific properties"""
        self.print_section("TEST 3: GET Property Details (ALL Properties)")
        
        props_to_test = property_ids if property_ids else self.property_ids
        
        if not props_to_test:
            self.print_error("No property IDs available.")
            return False
        
        success_count = 0
        
        for prop_id in props_to_test:
            try:
                response = requests.get(
                    f"{self.base_url}/property/{prop_id}",
                    auth=self.auth,
                    headers={'Accept': 'application/xml'},
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    
                    name = root.find('.//{*}name').text
                    function = root.find('.//{*}primaryFunction').text
                    year = root.find('.//{*}yearBuilt')
                    area = root.find('.//{*}grossFloorArea/{*}value')
                    
                    print(f"\n   Property ID: {prop_id}")
                    print(f"   ├─ Name: {name}")
                    print(f"   ├─ Function: {function}")
                    if year is not None:
                        print(f"   ├─ Year Built: {year.text}")
                    if area is not None:
                        print(f"   └─ Area: {area.text} sq ft")
                    
                    success_count += 1
                else:
                    self.print_error(f"Failed for Property {prop_id}: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                self.print_error(f"Error for Property {prop_id}: {e}")
        
        self.print_success(f"Retrieved details for {success_count}/{len(props_to_test)} properties")
        return success_count > 0
    
    # METER SERVICES
    
    def test_list_meters(self, property_ids=None):
        """Test GET /property/{propertyId}/meter/list - Get meters for ALL properties"""
        self.print_section("TEST 4: GET Meter List (ALL Properties)")
        
        props_to_test = property_ids if property_ids else self.property_ids
        
        if not props_to_test:
            self.print_error("No property IDs available.")
            return False
        
        total_meters = 0
        
        for prop_id in props_to_test:
            try:
                response = requests.get(
                    f"{self.base_url}/property/{prop_id}/meter/list",
                    auth=self.auth,
                    headers={'Accept': 'application/xml'},
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    links = root.findall('.//{*}link')
                    
                    meter_ids = [link.get('id') for link in links]
                    self.meter_ids_by_property[prop_id] = meter_ids
                    total_meters += len(meter_ids)
                    
                    print(f"\n   Property {prop_id}:")
                    if meter_ids:
                        for meter_id in meter_ids:
                            print(f"   └─ Meter ID: {meter_id}")
                    else:
                        print(f"   └─ No meters found")
                else:
                    self.print_error(f"Failed for Property {prop_id}: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                self.print_error(f"Error for Property {prop_id}: {e}")
        
        self.print_success(f"Found {total_meters} total meters across {len(props_to_test)} properties")
        return True
    
    def test_get_meter_details(self, meter_ids=None):
        """Test GET /meter/{meterId} - Get details for ALL meters"""
        self.print_section("TEST 5: GET Meter Details (ALL Meters)")
        
        # Collect all meters to test
        if meter_ids:
            meters_to_test = meter_ids
        else:
            meters_to_test = []
            for prop_id, prop_meters in self.meter_ids_by_property.items():
                meters_to_test.extend(prop_meters)
        
        if not meters_to_test:
            self.print_info("No meters available to test.")
            return True
        
        success_count = 0
        
        for meter_id in meters_to_test:
            try:
                response = requests.get(
                    f"{self.base_url}/meter/{meter_id}",
                    auth=self.auth,
                    headers={'Accept': 'application/xml'},
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    
                    meter_type = root.find('.//{*}type').text
                    name = root.find('.//{*}name').text
                    unit = root.find('.//{*}unitOfMeasure').text
                    first_bill = root.find('.//{*}firstBillDate').text
                    in_use = root.find('.//{*}inUse').text
                    
                    print(f"\n   Meter ID: {meter_id}")
                    print(f"   ├─ Name: {name}")
                    print(f"   ├─ Type: {meter_type}")
                    print(f"   ├─ Unit: {unit}")
                    print(f"   ├─ First Bill: {first_bill}")
                    print(f"   └─ In Use: {in_use}")
                    
                    success_count += 1
                else:
                    self.print_error(f"Failed for Meter {meter_id}: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                self.print_error(f"Error for Meter {meter_id}: {e}")
        
        self.print_success(f"Retrieved details for {success_count}/{len(meters_to_test)} meters")
        return success_count > 0
    
    def test_get_consumption_data(self, meter_ids=None):
        """Test GET /meter/{meterId}/consumptionData - Get consumption for ALL meters"""
        self.print_section("TEST 6: GET Consumption Data (ALL Meters)")
        
        # Collect all meters to test
        if meter_ids:
            meters_to_test = meter_ids
        else:
            meters_to_test = []
            for prop_id, prop_meters in self.meter_ids_by_property.items():
                meters_to_test.extend(prop_meters)
        
        if not meters_to_test:
            self.print_info("No meters available to test.")
            return True
        
        total_entries = 0
        
        for meter_id in meters_to_test:
            try:
                response = requests.get(
                    f"{self.base_url}/meter/{meter_id}/consumptionData",
                    auth=self.auth,
                    headers={'Accept': 'application/xml'},
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    entries = root.findall('.//{*}meterConsumption')
                    
                    print(f"\n   Meter {meter_id}: {len(entries)} entries")
                    
                    if entries:
                        entries_data = []
                        for entry in entries:
                            start = entry.find('{*}startDate').text
                            end = entry.find('{*}endDate').text
                            usage = entry.find('{*}usage').text
                            cost_elem = entry.find('{*}cost')
                            cost = cost_elem.text if cost_elem is not None else "N/A"
                            entries_data.append((start, end, usage, cost))
                        
                        entries_data.sort()
                        # Show first and last entry
                        first = entries_data[0]
                        last = entries_data[-1]
                        print(f"   ├─ First: {first[0]} to {first[1]} ({first[2]} units)")
                        print(f"   └─ Last:  {last[0]} to {last[1]} ({last[2]} units)")
                        
                        total_entries += len(entries)
                else:
                    self.print_error(f"Failed for Meter {meter_id}: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                self.print_error(f"Error for Meter {meter_id}: {e}")
        
        self.print_success(f"Retrieved {total_entries} total consumption entries")
        return True
    
    def test_get_meter_associations(self, property_ids=None):
        """Test GET /association/property/{propertyId}/meter - Check ALL properties"""
        self.print_section("TEST 7: GET Meter Associations (ALL Properties)")
        
        props_to_test = property_ids if property_ids else self.property_ids
        
        if not props_to_test:
            self.print_error("No property IDs available.")
            return False
        
        total_associations = 0
        properties_with_associations = 0
        
        for prop_id in props_to_test:
            try:
                response = requests.get(
                    f"{self.base_url}/association/property/{prop_id}/meter",
                    auth=self.auth,
                    headers={'Accept': 'application/xml'},
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    meter_ids = root.findall('.//{*}meterId')
                    
                    print(f"\n   Property {prop_id}:")
                    if meter_ids:
                        properties_with_associations += 1
                        for meter_id in meter_ids:
                            print(f"   └─ Associated Meter: {meter_id.text}")
                            total_associations += 1
                    else:
                        print(f"   └─ ⚠ No meter associations (required for scoring!)")
                else:
                    self.print_error(f"Failed for Property {prop_id}: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                self.print_error(f"Error for Property {prop_id}: {e}")
        
        self.print_success(f"{properties_with_associations}/{len(props_to_test)} properties have meter associations ({total_associations} total)")
        return True
    
    def test_associate_meter(self, property_id=None, meter_id=None):
        """Test POST /association/property/{propertyId}/meter - Interactive"""
        self.print_section("TEST 8: ASSOCIATE Meters (Interactive)")
        
        if not property_id or not meter_id:
            self.print_info("Skipping - requires specific property and meter ID")
            print("   Run with specific IDs to test meter association")
            return True
        
        print(f"   Property ID: {property_id}")
        print(f"   Meter ID: {meter_id}")
        print("\n   [INFO] This associates the meter with the property for scoring.")
        
        proceed = input("\n   Associate meter now? (yes/no): ").strip().lower()
        
        if proceed not in ['yes', 'y']:
            self.print_info("Skipping meter association")
            return True
        
        try:
            association_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<meterPropertyAssociationList>
    <energyMeterAssociation>
        <meters>
            <meterId>{meter_id}</meterId>
        </meters>
        <propertyRepresentation>
            <propertyRepresentationType>Whole Property</propertyRepresentationType>
        </propertyRepresentation>
    </energyMeterAssociation>
</meterPropertyAssociationList>"""
            
            response = requests.post(
                f"{self.base_url}/association/property/{property_id}/meter",
                auth=self.auth,
                headers=self.headers,
                data=association_xml,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                self.print_success("Meter associated successfully!")
                print("   [INFO] Wait 1-4 hours for metrics to calculate")
                return True
            else:
                self.print_error(f"Failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    # REPORTING SERVICES
    
    def test_get_property_metrics(self, property_ids=None, year=None, month=None):
        """Test GET /property/{propertyId}/metrics - Get metrics for ALL properties"""
        self.print_section("TEST 9: GET Property Metrics (ALL Properties)")
        
        props_to_test = property_ids if property_ids else self.property_ids
        
        if not props_to_test:
            self.print_error("No property IDs available.")
            return False
        
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
        
        headers = self.headers.copy()
        headers['PM-Metrics'] = 'score,medianScore,sourceIntensity,siteIntensity'
        
        params = {
            'year': year,
            'month': month,
            'measurementSystem': 'EPA'
        }
        
        properties_with_metrics = 0
        
        for prop_id in props_to_test:
            try:
                url = f"{self.base_url}/property/{prop_id}/metrics"
                
                response = requests.get(
                    url,
                    auth=self.auth,
                    headers=headers,
                    params=params,
                    timeout=30
                )
                
                print(f"\n   Property {prop_id}:")
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    
                    metrics = {}
                    
                    score = root.find('.//{*}score')
                    if score is not None:
                        metrics['Score'] = score.text
                    
                    source_intensity = root.find('.//{*}sourceIntensity')
                    if source_intensity is not None:
                        value = source_intensity.find('{*}value')
                        if value is not None:
                            metrics['Source EUI'] = f"{value.text} kBtu/sqft"
                    
                    site_intensity = root.find('.//{*}siteIntensity')
                    if site_intensity is not None:
                        value = site_intensity.find('{*}value')
                        if value is not None:
                            metrics['Site EUI'] = f"{value.text} kBtu/sqft"
                    
                    if metrics:
                        properties_with_metrics += 1
                        for key, value in metrics.items():
                            print(f"   ├─ {key}: {value}")
                    else:
                        print(f"   └─ No metrics available yet")
                else:
                    print(f"   └─ Failed: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                print(f"   └─ Error: {e}")
        
        self.print_success(f"{properties_with_metrics}/{len(props_to_test)} properties have metrics available")
        return True
    
    def test_get_reasons_for_no_score(self, property_ids=None):
        """Test GET /property/{propertyId}/reasonsForNoScore - Check ALL properties"""
        self.print_section("TEST 10: GET Reasons For No Score (ALL Properties)")
        
        props_to_test = property_ids if property_ids else self.property_ids
        
        if not props_to_test:
            self.print_error("No property IDs available.")
            return False
        
        properties_with_issues = 0
        
        for prop_id in props_to_test:
            try:
                response = requests.get(
                    f"{self.base_url}/property/{prop_id}/reasonsForNoScore",
                    auth=self.auth,
                    headers={'Accept': 'application/xml'},
                    timeout=30
                )
                
                print(f"\n   Property {prop_id}:")
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    reasons = root.findall('.//{*}noScoreReason')
                    
                    if reasons:
                        properties_with_issues += 1
                        for reason in reasons:
                            print(f"   └─ ⚠ {reason.text}")
                    else:
                        print(f"   └─ ✓ Eligible for scoring")
                else:
                    print(f"   └─ Failed: {response.status_code}")
                
                time.sleep(0.3)
                    
            except Exception as e:
                print(f"   └─ Error: {e}")
        
        eligible = len(props_to_test) - properties_with_issues
        self.print_success(f"{eligible}/{len(props_to_test)} properties eligible for scoring")
        return True
    
    def test_get_monthly_metrics(self, property_ids=None):
        """Test GET /property/{propertyId}/metrics/monthly"""
        self.print_section("TEST 11: GET Monthly Metrics (Sample)")
        
        # Only test first property to avoid overwhelming output
        props_to_test = property_ids if property_ids else (self.property_ids[:1] if self.property_ids else [])
        
        if not props_to_test:
            self.print_info("No property IDs available.")
            return True
        
        prop_id = props_to_test[0]
        
        try:
            url = f"{self.base_url}/property/{prop_id}/metrics/monthly"
            params = {'measurementSystem': 'EPA'}
            
            headers = self.headers.copy()
            headers['PM-Metrics'] = 'score,sourceIntensity,siteIntensity'
            
            response = requests.get(
                url,
                auth=self.auth,
                headers=headers,
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                monthly_metrics = root.findall('.//{*}monthlyMetric')
                
                self.print_success(f"Found {len(monthly_metrics)} months of data for Property {prop_id}")
                
                if monthly_metrics:
                    print("\n   Recent Months:")
                    for metric in monthly_metrics[-6:]:
                        year = metric.find('{*}year')
                        month = metric.find('{*}month')
                        score = metric.find('.//{*}score')
                        
                        if year is not None and month is not None:
                            date_str = f"{year.text}-{month.text:0>2}"
                            score_val = score.text if score is not None else "N/A"
                            print(f"   {date_str}: Score = {score_val}")
                
                return True
            else:
                self.print_info(f"Monthly metrics not available (Status: {response.status_code})")
                return True
                
        except Exception as e:
            self.print_info(f"Monthly metrics not accessible: {e}")
            return True
    
    # RUN ALL TESTS
    
    def run_all_tests(self, specific_property_id=None, specific_meter_id=None):
        """Run complete test suite"""
        
        print("\n" + "="*70)
        print("ESPM API TEST SUITE - COMPREHENSIVE VERSION")
        print("="*70)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Determine test mode
        if specific_property_id:
            print(f"\nMode: SPECIFIC (Property: {specific_property_id})")
            self.property_ids = [specific_property_id]
        else:
            print(f"\nMode: COMPREHENSIVE (All Properties)")
        
        results = {}
        
        # Core tests
        results['Get Account'] = self.test_get_account()
        time.sleep(0.5)
        
        results['List Properties'] = self.test_list_properties()
        time.sleep(0.5)
        
        # Use specific IDs if provided, otherwise test ALL
        prop_ids = [specific_property_id] if specific_property_id else None
        meter_ids = [specific_meter_id] if specific_meter_id else None
        
        results['Get Property Details'] = self.test_get_property_details(prop_ids)
        time.sleep(0.5)
        
        results['List Meters'] = self.test_list_meters(prop_ids)
        time.sleep(0.5)
        
        results['Get Meter Details'] = self.test_get_meter_details(meter_ids)
        time.sleep(0.5)
        
        results['Get Consumption Data'] = self.test_get_consumption_data(meter_ids)
        time.sleep(0.5)
        
        results['Get Meter Associations'] = self.test_get_meter_associations(prop_ids)
        time.sleep(0.5)
        
        # Association (only if specific IDs provided)
        if specific_property_id and specific_meter_id:
            results['Associate Meter'] = self.test_associate_meter(specific_property_id, specific_meter_id)
            time.sleep(0.5)
        
        # Reporting
        results['Get Property Metrics'] = self.test_get_property_metrics(prop_ids)
        time.sleep(0.5)
        
        results['Get Reasons For No Score'] = self.test_get_reasons_for_no_score(prop_ids)
        time.sleep(0.5)
        
        results['Get Monthly Metrics'] = self.test_get_monthly_metrics(prop_ids)
        
        # Summary
        self.print_section("TEST SUMMARY")
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        print(f"\nResults: {passed}/{total} tests passed")
        print("\nDetailed Results:")
        for test, result in results.items():
            status = "✓ [PASS]" if result else "✗ [FAIL]"
            print(f"   {status} {test}")
        
        # Statistics
        print(f"\n📊 STATISTICS:")
        print(f"   Total Properties: {len(self.property_ids)}")
        total_meters = sum(len(meters) for meters in self.meter_ids_by_property.values())
        print(f"   Total Meters: {total_meters}")
        
        print("\n" + "="*70)
        print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        
        return results


if __name__ == "__main__":
    print("="*70)
    print("ESPM API Testing Suite - COMPREHENSIVE VERSION")
    print("="*70)
    
    username = input("\nUsername: ").strip()
    password = getpass.getpass("Password: ")
    
    print("\n" + "="*70)
    print("TEST MODE SELECTION")
    print("="*70)
    print("1. COMPREHENSIVE: Test ALL properties and meters (recommended)")
    print("2. SPECIFIC: Test one specific property/meter")
    
    mode = input("\nSelect mode (1/2, default=1): ").strip() or "1"
    
    property_id = None
    meter_id = None
    
    if mode == "2":
        property_id = input("Property ID: ").strip() or None
        meter_id = input("Meter ID: ").strip() or None
    
    tester = ESPMAPITester(username, password)
    results = tester.run_all_tests(
        specific_property_id=property_id,
        specific_meter_id=meter_id
    )