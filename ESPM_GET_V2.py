"""
ENERGY STAR Portfolio Manager - GET Operations (Read/Retrieve)
Comprehensive script for all READ operations - NO EXTERNAL DEPENDENCIES
"""

import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
from datetime import datetime
import time
import getpass

class ESPMGetOperations:
    def __init__(self, username, password, base_url="https://portfoliomanager.energystar.gov/ws"):
        self.username = username
        self.password = password
        self.base_url = base_url
        self.auth = HTTPBasicAuth(username, password)
        self.headers = {'Accept': 'application/xml'}
        self.account_id = None
        self.properties = {}
        self.meters = {}
        
    def print_section(self, title):
        print("\n" + "="*70)
        print(f" {title}")
        print("="*70)
    
    def print_table(self, headers, rows):
        """Print data in simple table format without external libraries"""
        if not rows:
            print("\n   No data found")
            return
        
        # Calculate column widths
        col_widths = [len(str(h)) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Print header
        print()
        header_line = "   " + " | ".join(str(h).ljust(w) for h, w in zip(headers, col_widths))
        print(header_line)
        print("   " + "-" * (len(header_line) - 3))
        
        # Print rows
        for row in rows:
            print("   " + " | ".join(str(cell).ljust(w) for cell, w in zip(row, col_widths)))
    
    def get_account_info(self):
        """Get account details"""
        self.print_section("ACCOUNT INFORMATION")
        
        try:
            response = requests.get(
                f"{self.base_url}/account",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                
                self.account_id = root.find('.//{*}id').text
                username = root.find('.//{*}username').text
                contact = root.find('.//{*}contact')
                
                data = [
                    ["Account ID", self.account_id],
                    ["Username", username],
                ]
                
                if contact is not None:
                    email = contact.find('{*}email')
                    first_name = contact.find('{*}firstName')
                    last_name = contact.find('{*}lastName')
                    
                    if email is not None:
                        data.append(["Email", email.text])
                    if first_name is not None and last_name is not None:
                        data.append(["Name", f"{first_name.text} {last_name.text}"])
                
                self.print_table(["Field", "Value"], data)
                return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    # ============================================================================
    # PROPERTY OPERATIONS
    # ============================================================================
    
    def list_properties(self, store=True):
        """List all properties"""
        self.print_section("PROPERTIES LIST")
        
        try:
            response = requests.get(
                f"{self.base_url}/account/{self.account_id}/property/list",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                links = root.findall('.//{*}link')
                
                property_ids = [link.get('id') for link in links]
                
                if store:
                    self.properties = {pid: {} for pid in property_ids}
                
                if property_ids:
                    print(f"\n Found {len(property_ids)} properties:")
                    for i, pid in enumerate(property_ids, 1):
                        print(f"   {i}. Property ID: {pid}")
                else:
                    print("\n  No properties found")
                
                return property_ids
            else:
                print(f" Failed: {response.status_code}")
                return []
                
        except Exception as e:
            print(f" Error: {e}")
            return []
    
    def get_property_details(self, property_id):
        """Get detailed property information"""
        self.print_section(f"PROPERTY DETAILS - {property_id}")
        
        try:
            response = requests.get(
                f"{self.base_url}/property/{property_id}",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                
                name = root.find('.//{*}name').text
                function = root.find('.//{*}primaryFunction').text
                construction = root.find('.//{*}constructionStatus').text
                year = root.find('.//{*}yearBuilt')
                area = root.find('.//{*}grossFloorArea/{*}value')
                num_buildings = root.find('.//{*}numberOfBuildings')
                occupancy = root.find('.//{*}occupancyPercentage')
                
                # Address
                address = root.find('.//{*}address')
                addr_str = "N/A"
                if address is not None:
                    addr_parts = []
                    if address.get('address1'):
                        addr_parts.append(address.get('address1'))
                    if address.get('city'):
                        addr_parts.append(address.get('city'))
                    if address.get('state'):
                        addr_parts.append(address.get('state'))
                    if address.get('postalCode'):
                        addr_parts.append(address.get('postalCode'))
                    addr_str = ", ".join(addr_parts)
                
                data = [
                    ["Property ID", property_id],
                    ["Name", name],
                    ["Primary Function", function],
                    ["Construction Status", construction],
                    ["Address", addr_str],
                ]
                
                if year is not None:
                    data.append(["Year Built", year.text])
                if area is not None:
                    data.append(["Gross Floor Area", f"{area.text} sq ft"])
                if num_buildings is not None:
                    data.append(["Number of Buildings", num_buildings.text])
                if occupancy is not None:
                    data.append(["Occupancy", f"{occupancy.text}%"])
                
                self.print_table(["Field", "Value"], data)
                
                # Store for later use
                if property_id in self.properties:
                    self.properties[property_id]['name'] = name
                    self.properties[property_id]['type'] = function
                
                return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    def get_all_properties_summary(self):
        """Get summary of all properties"""
        self.print_section("ALL PROPERTIES SUMMARY")
        
        property_ids = list(self.properties.keys()) if self.properties else self.list_properties()
        
        if not property_ids:
            print("\n No properties to display")
            return False
        
        rows = []
        for prop_id in property_ids:
            try:
                response = requests.get(
                    f"{self.base_url}/property/{prop_id}",
                    auth=self.auth,
                    headers=self.headers,
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    
                    name = root.find('.//{*}name').text
                    function = root.find('.//{*}primaryFunction').text
                    area = root.find('.//{*}grossFloorArea/{*}value')
                    area_val = area.text if area is not None else "N/A"
                    
                    # Truncate name if too long
                    name_short = name[:35] + "..." if len(name) > 35 else name
                    
                    rows.append([prop_id, name_short, function, area_val])
                
                time.sleep(0.3)
                    
            except Exception as e:
                rows.append([prop_id, "Error", str(e)[:20], "N/A"])
        
        self.print_table(["Property ID", "Name", "Type", "Area (sq ft)"], rows)
        return True
    
    # ============================================================================
    # METER OPERATIONS
    # ============================================================================
    
    def list_meters(self, property_id):
        """List all meters for a property"""
        self.print_section(f"METERS LIST - Property {property_id}")
        
        try:
            response = requests.get(
                f"{self.base_url}/property/{property_id}/meter/list",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                links = root.findall('.//{*}link')
                
                meter_ids = [link.get('id') for link in links]
                
                if meter_ids:
                    print(f"\n Found {len(meter_ids)} meters:")
                    for i, mid in enumerate(meter_ids, 1):
                        print(f"   {i}. Meter ID: {mid}")
                else:
                    print("\n  No meters found")
                
                return meter_ids
            else:
                print(f" Failed: {response.status_code}")
                return []
                
        except Exception as e:
            print(f" Error: {e}")
            return []
    
    def get_meter_details(self, meter_id):
        """Get detailed meter information"""
        self.print_section(f"METER DETAILS - {meter_id}")
        
        try:
            response = requests.get(
                f"{self.base_url}/meter/{meter_id}",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                
                meter_type = root.find('.//{*}type').text
                name = root.find('.//{*}name').text
                unit = root.find('.//{*}unitOfMeasure').text
                first_bill = root.find('.//{*}firstBillDate').text
                in_use = root.find('.//{*}inUse').text
                metered = root.find('.//{*}metered').text
                
                data = [
                    ["Meter ID", meter_id],
                    ["Name", name],
                    ["Type", meter_type],
                    ["Unit of Measure", unit],
                    ["First Bill Date", first_bill],
                    ["In Use", in_use],
                    ["Metered", metered],
                ]
                
                self.print_table(["Field", "Value"], data)
                return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    def get_all_meters_for_property(self, property_id):
        """Get details of all meters for a property"""
        self.print_section(f"ALL METERS - Property {property_id}")
        
        meter_ids = self.list_meters(property_id)
        
        if not meter_ids:
            return False
        
        print("\n" + "-"*70)
        
        rows = []
        for meter_id in meter_ids:
            try:
                response = requests.get(
                    f"{self.base_url}/meter/{meter_id}",
                    auth=self.auth,
                    headers=self.headers,
                    timeout=30
                )
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    
                    meter_type = root.find('.//{*}type').text
                    name = root.find('.//{*}name').text
                    unit = root.find('.//{*}unitOfMeasure').text
                    first_bill = root.find('.//{*}firstBillDate').text
                    in_use = root.find('.//{*}inUse').text
                    
                    # Truncate unit if too long
                    unit_short = unit[:20] + "..." if len(unit) > 20 else unit
                    
                    rows.append([meter_id, name[:20], meter_type, unit_short, first_bill, in_use])
                
                time.sleep(0.3)
                    
            except Exception as e:
                rows.append([meter_id, "Error", str(e)[:20], "N/A", "N/A", "N/A"])
        
        self.print_table(
            ["Meter ID", "Name", "Type", "Unit", "First Bill", "In Use"],
            rows
        )
        return True
    
    def get_consumption_data(self, meter_id, show_all=False):
        """Get consumption data for a meter"""
        self.print_section(f"CONSUMPTION DATA - Meter {meter_id}")
        
        try:
            response = requests.get(
                f"{self.base_url}/meter/{meter_id}/consumptionData",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                entries = root.findall('.//{*}meterConsumption')
                
                if not entries:
                    print("\n  No consumption data found")
                    return False
                
                print(f"\n Found {len(entries)} consumption entries")
                
                # Parse and sort entries
                data = []
                for entry in entries:
                    start = entry.find('{*}startDate').text
                    end = entry.find('{*}endDate').text
                    usage = entry.find('{*}usage').text
                    cost_elem = entry.find('{*}cost')
                    cost = cost_elem.text if cost_elem is not None else "N/A"
                    
                    data.append([start, end, usage, cost])
                
                data.sort()
                
                if show_all:
                    rows = data
                else:
                    # Show first 3 and last 3
                    if len(data) <= 6:
                        rows = data
                    else:
                        rows = data[:3] + [["...", "...", "...", "..."]] + data[-3:]
                
                self.print_table(["Start Date", "End Date", "Usage", "Cost ($)"], rows)
                
                # Summary statistics
                total_usage = sum(float(d[2]) for d in data if d[2] != "...")
                total_cost = sum(float(d[3]) for d in data if d[3] not in ["N/A", "..."])
                
                print(f"\n Summary:")
                print(f"   Total Entries: {len(data)}")
                print(f"   Date Range: {data[0][0]} to {data[-1][1]}")
                print(f"   Total Usage: {total_usage:,.0f}")
                if total_cost > 0:
                    print(f"   Total Cost: ${total_cost:,.2f}")
                
                return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    def get_meter_associations(self, property_id):
        """Get meter associations for a property"""
        self.print_section(f"METER ASSOCIATIONS - Property {property_id}")
        
        try:
            response = requests.get(
                f"{self.base_url}/association/property/{property_id}/meter",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                associations = root.findall('.//{*}energyMeterAssociation')
                
                if not associations:
                    print("\n  No meter associations found")
                    print("    Meters must be associated for scoring!")
                    return False
                
                print(f"\n Found {len(associations)} meter associations")
                
                rows = []
                for assoc in associations:
                    meter_ids = assoc.findall('.//{*}meterId')
                    rep_type = assoc.find('.//{*}propertyRepresentationType')
                    
                    for meter_id in meter_ids:
                        rep = rep_type.text if rep_type is not None else "N/A"
                        rows.append([meter_id.text, rep])
                
                self.print_table(["Meter ID", "Representation Type"], rows)
                return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    # ============================================================================
    # REPORTING & METRICS OPERATIONS
    # ============================================================================
    
    def get_property_metrics(self, property_id, year=None, month=None):
        """Get property metrics (score, EUI, etc.)"""
        self.print_section(f"PROPERTY METRICS - {property_id}")
        
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
        
        print(f"\nRequesting metrics for: {year}-{month:02d}")
        
        headers = self.headers.copy()
        headers['PM-Metrics'] = 'score,medianScore,sourceIntensity,siteIntensity,sourceEmissions,targetEmissions,totalGHGEmissions'
        
        params = {
            'year': year,
            'month': month,
            'measurementSystem': 'EPA'
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/property/{property_id}/metrics",
                auth=self.auth,
                headers=headers,
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                
                rows = []
                
                # ENERGY STAR Score
                score = root.find('.//{*}score')
                if score is not None:
                    rows.append(["ENERGY STAR Score", score.text])
                
                median_score = root.find('.//{*}medianScore')
                if median_score is not None:
                    rows.append(["Median Score", median_score.text])
                
                # Source EUI
                source_intensity = root.find('.//{*}sourceIntensity')
                if source_intensity is not None:
                    value = source_intensity.find('{*}value')
                    if value is not None:
                        rows.append(["Source EUI", f"{value.text} kBtu/sqft"])
                
                # Site EUI
                site_intensity = root.find('.//{*}siteIntensity')
                if site_intensity is not None:
                    value = site_intensity.find('{*}value')
                    if value is not None:
                        rows.append(["Site EUI", f"{value.text} kBtu/sqft"])
                
                # GHG Emissions
                total_ghg = root.find('.//{*}totalGHGEmissions')
                if total_ghg is not None:
                    value = total_ghg.find('{*}value')
                    if value is not None:
                        rows.append(["Total GHG Emissions", f"{value.text} MtCO2e"])
                
                if rows:
                    print("\n Metrics Available:")
                    self.print_table(["Metric", "Value"], rows)
                    return True
                else:
                    print("\n  No metrics available yet")
                    print("    Metrics typically take 1-4 hours to calculate")
                    print("    Check 'Reasons for No Score' for details")
                    return False
            else:
                print(f"\n  Metrics not available (Status: {response.status_code})")
                print("    This is normal if property was just created")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    def get_reasons_for_no_score(self, property_id):
        """Get reasons why property doesn't have a score"""
        self.print_section(f"REASONS FOR NO SCORE - {property_id}")
        
        try:
            response = requests.get(
                f"{self.base_url}/property/{property_id}/reasonsForNoScore",
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                reasons = root.findall('.//{*}noScoreReason')
                
                if reasons:
                    print("\n  Issues preventing score calculation:")
                    for i, reason in enumerate(reasons, 1):
                        print(f"   {i}. {reason.text}")
                    
                    # Provide helpful tips
                    print("\n Common Solutions:")
                    reason_texts = [r.text for r in reasons]
                    
                    if any("12 months" in r for r in reason_texts):
                        print("   • Ensure you have 12 consecutive months of data")
                    if any("natural gas" in r.lower() for r in reason_texts):
                        print("   • Add a Natural Gas meter (most buildings need both)")
                    if any("associated" in r.lower() for r in reason_texts):
                        print("   • Associate meters to the property")
                    if any("gap" in r.lower() for r in reason_texts):
                        print("   • Check meter firstBillDate matches data start")
                    
                    return False
                else:
                    print("\n Property is eligible for scoring!")
                    print("    If score not showing, wait 1-4 hours for calculation")
                    return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    def get_monthly_metrics(self, property_id, show_recent=6):
        """Get monthly metrics history"""
        self.print_section(f"MONTHLY METRICS - Property {property_id}")
        
        headers = self.headers.copy()
        headers['PM-Metrics'] = 'score,sourceIntensity,siteIntensity'
        
        params = {'measurementSystem': 'EPA'}
        
        try:
            response = requests.get(
                f"{self.base_url}/property/{property_id}/metrics/monthly",
                auth=self.auth,
                headers=headers,
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                monthly_metrics = root.findall('.//{*}monthlyMetric')
                
                if not monthly_metrics:
                    print("\n  No monthly metrics available yet")
                    return False
                
                print(f"\n Found {len(monthly_metrics)} months of metrics")
                
                rows = []
                for metric in monthly_metrics[-show_recent:]:
                    year = metric.find('{*}year')
                    month = metric.find('{*}month')
                    score = metric.find('.//{*}score')
                    source_eui = metric.find('.//{*}sourceIntensity/{*}value')
                    site_eui = metric.find('.//{*}siteIntensity/{*}value')
                    
                    if year is not None and month is not None:
                        date_str = f"{year.text}-{int(month.text):02d}"
                        score_val = score.text if score is not None else "N/A"
                        source_val = source_eui.text if source_eui is not None else "N/A"
                        site_val = site_eui.text if site_eui is not None else "N/A"
                        
                        rows.append([date_str, score_val, source_val, site_val])
                
                if rows:
                    print(f"\nShowing recent {show_recent} months:")
                    self.print_table(
                        ["Month", "Score", "Source EUI", "Site EUI"],
                        rows
                    )
                    return True
                else:
                    print("\n  No parseable metrics data")
                    return False
            else:
                print(f"\n  Monthly metrics not available (Status: {response.status_code})")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    # ============================================================================
    # COMPLETE PROPERTY REPORT
    # ============================================================================
    
    def get_complete_property_report(self, property_id):
        """Generate a complete report for a property"""
        self.print_section(f" COMPLETE PROPERTY REPORT")
        print(f"Property ID: {property_id}")
        
        # 1. Property Details
        self.get_property_details(property_id)
        time.sleep(0.5)
        
        # 2. Meters
        self.get_all_meters_for_property(property_id)
        time.sleep(0.5)
        
        # 3. Meter Associations
        self.get_meter_associations(property_id)
        time.sleep(0.5)
        
        # 4. Current Metrics
        self.get_property_metrics(property_id)
        time.sleep(0.5)
        
        # 5. Reasons for No Score
        self.get_reasons_for_no_score(property_id)
        time.sleep(0.5)
        
        # 6. Monthly Metrics
        self.get_monthly_metrics(property_id)
        
        self.print_section(" REPORT COMPLETE")
        print(f"\n View in Web UI:")
        print(f"   https://portfoliomanager.energystar.gov/pmtest/pm/property/{property_id}/summary")
    
    def get_portfolio_summary(self):
        """Get summary of entire portfolio"""
        self.print_section(" PORTFOLIO SUMMARY")
        
        property_ids = self.list_properties()
        
        if not property_ids:
            print("\n No properties in portfolio")
            return False
        
        print(f"\n Analyzing {len(property_ids)} properties...")
        
        summary_data = []
        
        for prop_id in property_ids:
            try:
                # Get property info
                prop_response = requests.get(
                    f"{self.base_url}/property/{prop_id}",
                    auth=self.auth,
                    headers=self.headers,
                    timeout=30
                )
                
                if prop_response.status_code == 200:
                    root = ET.fromstring(prop_response.content)
                    name = root.find('.//{*}name').text
                    prop_type = root.find('.//{*}primaryFunction').text
                    
                    # Truncate if too long
                    name_short = name[:25] + "..." if len(name) > 25 else name
                    
                    # Get metrics
                    headers = self.headers.copy()
                    headers['PM-Metrics'] = 'score'
                    
                    metrics_response = requests.get(
                        f"{self.base_url}/property/{prop_id}/metrics",
                        auth=self.auth,
                        headers=headers,
                        params={
                            'year': datetime.now().year,
                            'month': datetime.now().month,
                            'measurementSystem': 'EPA'
                        },
                        timeout=30
                    )
                    
                    score = "N/A"
                    if metrics_response.status_code == 200:
                        metrics_root = ET.fromstring(metrics_response.content)
                        score_elem = metrics_root.find('.//{*}score')
                        if score_elem is not None:
                            score = score_elem.text
                    
                    # Count meters
                    meter_response = requests.get(
                        f"{self.base_url}/property/{prop_id}/meter/list",
                        auth=self.auth,
                        headers=self.headers,
                        timeout=30
                    )
                    
                    meter_count = 0
                    if meter_response.status_code == 200:
                        meter_root = ET.fromstring(meter_response.content)
                        meter_count = len(meter_root.findall('.//{*}link'))
                    
                    summary_data.append([prop_id, name_short, prop_type, meter_count, score])
                
                time.sleep(0.5)
                    
            except Exception as e:
                summary_data.append([prop_id, "Error", str(e)[:20], 0, "N/A"])
        
        self.print_table(
            ["Property ID", "Name", "Type", "Meters", "Score"],
            summary_data
        )
        
        # Statistics
        total_with_score = sum(1 for d in summary_data if d[4] != "N/A")
        total_meters = sum(d[3] for d in summary_data if isinstance(d[3], int))
        
        print(f"\n Statistics:")
        print(f"   Total Properties: {len(property_ids)}")
        print(f"   Properties with Score: {total_with_score}")
        print(f"   Total Meters: {total_meters}")
        
        return True


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("ENERGY STAR Portfolio Manager - GET Operations")
    print("READ & RETRIEVE All Data (No External Dependencies)")
    print("="*70)
    
    username = input("\nUsername: ").strip()
    password = getpass.getpass("Password: ")
    
    # Initialize
    getter = ESPMGetOperations(username, password)
    
    print("\n Authenticating...")
    if not getter.get_account_info():
        print(" Authentication failed")
        exit(1)
    
    # Menu
    while True:
        print("\n" + "="*70)
        print("GET OPERATIONS MENU")
        print("="*70)
        print("1.  List All Properties")
        print("2.  Get Property Details")
        print("3.  Get All Properties Summary")
        print("4.  List Meters for Property")
        print("5.  Get Meter Details")
        print("6.  Get All Meters for Property")
        print("7.  Get Consumption Data")
        print("8.  Get Meter Associations")
        print("9.  Get Property Metrics (Score, EUI)")
        print("10. Get Reasons for No Score")
        print("11. Get Monthly Metrics")
        print("12. Generate Complete Property Report")
        print("13. Get Portfolio Summary (All Properties)")
        print("14. Exit")
        
        choice = input("\nSelect option (1-14): ").strip()
        
        if choice == "1":
            getter.list_properties()
        
        elif choice == "2":
            prop_id = input("Property ID: ").strip()
            getter.get_property_details(prop_id)
        
        elif choice == "3":
            getter.get_all_properties_summary()
        
        elif choice == "4":
            prop_id = input("Property ID: ").strip()
            getter.list_meters(prop_id)
        
        elif choice == "5":
            meter_id = input("Meter ID: ").strip()
            getter.get_meter_details(meter_id)
        
        elif choice == "6":
            prop_id = input("Property ID: ").strip()
            getter.get_all_meters_for_property(prop_id)
        
        elif choice == "7":
            meter_id = input("Meter ID: ").strip()
            show_all = input("Show all entries? (yes/no, default=no): ").strip().lower()
            getter.get_consumption_data(meter_id, show_all in ['yes', 'y'])
        
        elif choice == "8":
            prop_id = input("Property ID: ").strip()
            getter.get_meter_associations(prop_id)
        
        elif choice == "9":
            prop_id = input("Property ID: ").strip()
            year = input("Year (or press Enter for current): ").strip()
            month = input("Month (or press Enter for current): ").strip()
            getter.get_property_metrics(
                prop_id,
                int(year) if year else None,
                int(month) if month else None
            )
        
        elif choice == "10":
            prop_id = input("Property ID: ").strip()
            getter.get_reasons_for_no_score(prop_id)
        
        elif choice == "11":
            prop_id = input("Property ID: ").strip()
            getter.get_monthly_metrics(prop_id)
        
        elif choice == "12":
            prop_id = input("Property ID: ").strip()
            getter.get_complete_property_report(prop_id)
        
        elif choice == "13":
            getter.get_portfolio_summary()
        
        elif choice == "14":
            print("\n Exit!")
            break
        
        else:
            print(" Invalid choice")