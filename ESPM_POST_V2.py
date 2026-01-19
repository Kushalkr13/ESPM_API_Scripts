"""
ENERGY STAR Portfolio Manager - POST Operations (Create/Update)
Comprehensive script for all CREATE and UPDATE operations
"""

import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import time
import getpass

class ESPMPostOperations:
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
        
    def print_section(self, title):
        print("\n" + "="*70)
        print(f" {title}")
        print("="*70)
    
    def get_account_id(self):
        """Get account ID for authenticated user"""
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
                return self.account_id
            else:
                print(f" Failed to get account: {response.status_code}")
                return None
        except Exception as e:
            print(f" Error: {e}")
            return None
    
    # ============================================================================
    # PROPERTY OPERATIONS
    # ============================================================================
    
    def create_property(self, name=None, property_type="Office", area=50000, year_built=2010):
        """Create a new property"""
        self.print_section("CREATE PROPERTY")
        
        if not self.account_id:
            print(" No account ID. Run get_account_id() first")
            return None
        
        if not name:
            name = f"API Property {datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        property_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<property>
    <name>{name}</name>
    <constructionStatus>Existing</constructionStatus>
    <primaryFunction>{property_type}</primaryFunction>
    <grossFloorArea units="Square Feet">
        <value>{area}</value>
    </grossFloorArea>
    <yearBuilt>{year_built}</yearBuilt>
    <address address1="123 Energy Street" city="Washington" state="DC" postalCode="20001" country="US"/>
    <numberOfBuildings>1</numberOfBuildings>
    <isFederalProperty>false</isFederalProperty>
    <occupancyPercentage>95</occupancyPercentage>
</property>"""
        
        try:
            response = requests.post(
                f"{self.base_url}/account/{self.account_id}/property",
                auth=self.auth,
                headers=self.headers,
                data=property_xml,
                timeout=30
            )
            
            if response.status_code == 201:
                location = response.headers.get('Location', '')
                property_id = location.split('/')[-1] if location else None
                
                if not property_id:
                    root = ET.fromstring(response.content)
                    property_id = root.find('.//{*}id').text
                
                print(f" Property Created!")
                print(f"   Name: {name}")
                print(f"   Property ID: {property_id}")
                print(f"   Type: {property_type}")
                print(f"   Area: {area:,} sq ft")
                return property_id
            else:
                print(f" Failed: {response.status_code}")
                print(f"   {response.text[:300]}")
                return None
        except Exception as e:
            print(f" Error: {e}")
            return None
    
    def update_property(self, property_id, updates={}):
        """Update existing property"""
        self.print_section(f"UPDATE PROPERTY {property_id}")
        
        # First get current property data
        try:
            response = requests.get(
                f"{self.base_url}/property/{property_id}",
                auth=self.auth,
                headers={'Accept': 'application/xml'},
                timeout=30
            )
            
            if response.status_code != 200:
                print(f" Failed to get property: {response.status_code}")
                return False
            
            root = ET.fromstring(response.content)
            
            # Update fields
            if 'name' in updates:
                name_elem = root.find('.//{*}name')
                if name_elem is not None:
                    name_elem.text = updates['name']
            
            if 'occupancy' in updates:
                occ_elem = root.find('.//{*}occupancyPercentage')
                if occ_elem is not None:
                    occ_elem.text = str(updates['occupancy'])
            
            # Send update
            updated_xml = ET.tostring(root, encoding='unicode')
            
            response = requests.put(
                f"{self.base_url}/property/{property_id}",
                auth=self.auth,
                headers=self.headers,
                data=updated_xml,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f" Property Updated!")
                for key, value in updates.items():
                    print(f"   {key}: {value}")
                return True
            else:
                print(f" Failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    def add_property_use_details(self, property_id, property_type="Office"):
        """Add detailed property use characteristics"""
        self.print_section(f"ADD PROPERTY USE DETAILS - {property_type}")
        
        # Different templates for different property types
        if property_type == "Office":
            use_xml = """<?xml version="1.0" encoding="UTF-8"?>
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
        
        elif property_type == "Hotel":
            use_xml = """<?xml version="1.0" encoding="UTF-8"?>
<propertyUse>
    <name>Hotel</name>
    <useDetails>
        <totalGrossFloorArea>
            <value>50000</value>
            <units>Square Feet</units>
        </totalGrossFloorArea>
        <numberOfRooms>100</numberOfRooms>
        <percentCooled>100</percentCooled>
        <percentHeated>100</percentHeated>
        <laundryFacility>true</laundryFacility>
        <commercialKitchen>true</commercialKitchen>
    </useDetails>
</propertyUse>"""
        
        elif property_type == "Data Center":
            use_xml = """<?xml version="1.0" encoding="UTF-8"?>
<propertyUse>
    <name>Data Center</name>
    <useDetails>
        <totalGrossFloorArea>
            <value>50000</value>
            <units>Square Feet</units>
        </totalGrossFloorArea>
        <estimatesApplied>No</estimatesApplied>
        <coolingEquipmentRedundancy>Fully Redundant</coolingEquipmentRedundancy>
        <itEnergyMeterConfiguration>IT Meter - Configuration A</itEnergyMeterConfiguration>
        <upsSystemRedundancy>2N Redundant</upsSystemRedundancy>
    </useDetails>
</propertyUse>"""
        
        else:
            print(f" Property type '{property_type}' not implemented")
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/property/{property_id}/propertyUse",
                auth=self.auth,
                headers=self.headers,
                data=use_xml,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                print(f" Property Use Details Added!")
                print(f"   Type: {property_type}")
                print(f"   This enables ENERGY STAR score calculation")
                return True
            else:
                print(f" Failed: {response.status_code}")
                print(f"   {response.text[:300]}")
                return False
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    # ============================================================================
    # METER OPERATIONS
    # ============================================================================
    
    def create_meter(self, property_id, meter_type="Electric", name=None, months_back=12):
        """Create a meter with proper first bill date"""
        self.print_section(f"CREATE {meter_type.upper()} METER")
        
        if not name:
            name = f"{meter_type} Meter"
        
        # Calculate first bill date
        end_date = datetime.now().replace(day=1)
        first_data_month = end_date - relativedelta(months=months_back)
        first_bill_date = first_data_month.strftime('%Y-%m-%d')
        
        # Meter type specific settings
        meter_configs = {
            "Electric": {
                "unit": "kWh (thousand Watt-hours)",
                "metered": "true"
            },
            "Natural Gas": {
                "unit": "ccf (hundred cubic feet)",
                "metered": "true"
            },
            "Water": {
                "unit": "Gallons (US)",
                "metered": "true"
            },
            "Fuel Oil (No. 2)": {
                "unit": "Gallons (US)",
                "metered": "true"
            },
            "Diesel": {
                "unit": "Gallons (US)",
                "metered": "true"
            },
            "Propane": {
                "unit": "Gallons (US)",
                "metered": "true"
            }
        }
        
        if meter_type not in meter_configs:
            print(f" Unsupported meter type: {meter_type}")
            return None
        
        config = meter_configs[meter_type]
        
        meter_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<meter>
    <type>{meter_type}</type>
    <name>{name}</name>
    <metered>{config['metered']}</metered>
    <unitOfMeasure>{config['unit']}</unitOfMeasure>
    <firstBillDate>{first_bill_date}</firstBillDate>
    <inUse>true</inUse>
</meter>"""
        
        try:
            response = requests.post(
                f"{self.base_url}/property/{property_id}/meter",
                auth=self.auth,
                headers=self.headers,
                data=meter_xml,
                timeout=30
            )
            
            if response.status_code == 201:
                location = response.headers.get('Location', '')
                meter_id = location.split('/')[-1] if location else None
                
                if not meter_id:
                    root = ET.fromstring(response.content)
                    meter_id = root.find('.//{*}id').text
                
                print(f" {meter_type} Meter Created!")
                print(f"   Meter ID: {meter_id}")
                print(f"   Name: {name}")
                print(f"   Unit: {config['unit']}")
                print(f"   First Bill Date: {first_bill_date}")
                return meter_id
            else:
                print(f" Failed: {response.status_code}")
                print(f"   {response.text[:300]}")
                return None
        except Exception as e:
            print(f" Error: {e}")
            return None
    
    def add_consumption_data(self, meter_id, meter_type="Electric", months=12):
        """Add consumption data for a meter"""
        self.print_section(f"ADD CONSUMPTION DATA - {months} months")
        
        # Usage patterns by meter type
        base_usage = {
            "Electric": 25000,
            "Natural Gas": 1000,
            "Water": 50000,
            "Fuel Oil (No. 2)": 500,
            "Diesel": 300,
            "Propane": 400
        }
        
        cost_per_unit = {
            "Electric": 0.12,
            "Natural Gas": 0.80,
            "Water": 0.005,
            "Fuel Oil (No. 2)": 3.50,
            "Diesel": 3.80,
            "Propane": 2.50
        }
        
        base = base_usage.get(meter_type, 10000)
        cost_rate = cost_per_unit.get(meter_type, 0.10)
        
        end_date = datetime.now().replace(day=1)
        success_count = 0
        
        for i in range(months):
            month_start = end_date - relativedelta(months=i+1)
            month_end = end_date - relativedelta(months=i) - timedelta(days=1)
            
            # Seasonal variation
            seasonal = 1.0 + 0.3 * abs(((i - 6) / 6))
            usage = int(base * seasonal)
            cost = round(usage * cost_rate, 2)
            
            consumption_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<meterData>
    <meterConsumption>
        <startDate>{month_start.strftime('%Y-%m-%d')}</startDate>
        <endDate>{month_end.strftime('%Y-%m-%d')}</endDate>
        <usage>{usage}</usage>
        <cost>{cost}</cost>
    </meterConsumption>
</meterData>"""
            
            try:
                response = requests.post(
                    f"{self.base_url}/meter/{meter_id}/consumptionData",
                    auth=self.auth,
                    headers=self.headers,
                    data=consumption_xml,
                    timeout=30
                )
                
                if response.status_code in [200, 201]:
                    success_count += 1
                    print(f"    Month {i+1}/{months}: {month_start.strftime('%Y-%m')} - {usage:,} units - ${cost:,.2f}")
                else:
                    print(f"    Month {i+1}/{months}: Failed ({response.status_code})")
                
                time.sleep(0.3)
                
            except Exception as e:
                print(f"    Month {i+1}/{months}: Error - {e}")
        
        print(f"\n Upload Complete: {success_count}/{months} months")
        return success_count == months
    
    def associate_meter_to_property(self, property_id, meter_id):
        """Associate meter with property for whole property representation"""
        self.print_section("ASSOCIATE METER TO PROPERTY")
        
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
        
        try:
            response = requests.post(
                f"{self.base_url}/association/property/{property_id}/meter",
                auth=self.auth,
                headers=self.headers,
                data=association_xml,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                print(f" Meter Associated Successfully!")
                print(f"   Property ID: {property_id}")
                print(f"   Meter ID: {meter_id}")
                print(f"   Type: Whole Property")
                print(f"\n Wait 1-4 hours for metrics to calculate")
                return True
            else:
                print(f" Failed: {response.status_code}")
                print(f"   {response.text[:300]}")
                return False
        except Exception as e:
            print(f" Error: {e}")
            return False
    
    # ============================================================================
    # COMPLETE WORKFLOWS
    # ============================================================================
    
    def create_complete_property(self, property_type="Office", with_natural_gas=True):
        """Create a complete property with all meters and data"""
        self.print_section(f" CREATE COMPLETE {property_type.upper()} PROPERTY")
        
        print("\n This will create:")
        print("   1. Property")
        print("   2. Electric meter + 12 months data")
        if with_natural_gas:
            print("   3. Natural Gas meter + 12 months data")
        print("   4. Property use details")
        print("   5. Meter associations")
        print("\n Total time: ~1-2 minutes")
        
        proceed = input("\nContinue? (yes/no): ").strip().lower()
        if proceed not in ['yes', 'y']:
            print(" Cancelled")
            return None
        
        # Step 1: Create property
        property_id = self.create_property(property_type=property_type)
        if not property_id:
            return None
        time.sleep(1)
        
        # Step 2: Create electric meter
        electric_meter_id = self.create_meter(property_id, "Electric")
        if not electric_meter_id:
            return None
        time.sleep(1)
        
        # Step 3: Add electric consumption
        self.add_consumption_data(electric_meter_id, "Electric")
        time.sleep(1)
        
        # Step 4: Associate electric meter
        self.associate_meter_to_property(property_id, electric_meter_id)
        time.sleep(1)
        
        # Step 5: Create natural gas meter (if requested)
        if with_natural_gas:
            gas_meter_id = self.create_meter(property_id, "Natural Gas")
            if gas_meter_id:
                time.sleep(1)
                self.add_consumption_data(gas_meter_id, "Natural Gas")
                time.sleep(1)
                self.associate_meter_to_property(property_id, gas_meter_id)
                time.sleep(1)
        
        # Step 6: Add property use details
        self.add_property_use_details(property_id, property_type)
        
        # Summary
        self.print_section(" PROPERTY CREATION COMPLETE!")
        print(f"\n Summary:")
        print(f"   Property ID: {property_id}")
        print(f"   Electric Meter: {electric_meter_id}")
        if with_natural_gas:
            print(f"   Gas Meter: {gas_meter_id}")
        print(f"\n View in Web UI:")
        print(f"   https://portfoliomanager.energystar.gov/pmtest/pm/property/{property_id}/summary")
        print(f"\n NEXT STEPS:")
        print(f"   1. Wait 1-4 hours for metrics to calculate")
        print(f"   2. Run GET script to check metrics")
        print(f"   3. Check 'Reasons for No Score' if needed")
        
        return property_id


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("ENERGY STAR Portfolio Manager - POST Operations")
    print("CREATE & UPDATE All Resources")
    print("="*70)
    
    username = input("\nUsername: ").strip()
    password = getpass.getpass("Password: ")
    
    # Initialize
    poster = ESPMPostOperations(username, password)
    
    print("\n Authenticating...")
    if not poster.get_account_id():
        print(" Authentication failed")
        exit(1)
    
    print(f" Authenticated as Account: {poster.account_id}")
    
    # Menu
    while True:
        print("\n" + "="*70)
        print("POST OPERATIONS MENU")
        print("="*70)
        print("1. Create Complete Property (Office with Electric + Gas)")
        print("2. Create Complete Property (Office with Electric only)")
        print("3. Create Property Only")
        print("4. Create Meter Only")
        print("5. Add Consumption Data to Existing Meter")
        print("6. Associate Meter to Property")
        print("7. Add Property Use Details")
        print("8. Update Property")
        print("9. Exit")
        
        choice = input("\nSelect option (1-9): ").strip()
        
        if choice == "1":
            poster.create_complete_property("Office", with_natural_gas=True)
        
        elif choice == "2":
            poster.create_complete_property("Office", with_natural_gas=False)
        
        elif choice == "3":
            name = input("Property name (or press Enter for auto): ").strip() or None
            poster.create_property(name=name)
        
        elif choice == "4":
            prop_id = input("Property ID: ").strip()
            print("\nMeter types: Electric, Natural Gas, Water, Fuel Oil (No. 2), Diesel, Propane")
            meter_type = input("Meter type: ").strip()
            poster.create_meter(prop_id, meter_type)
        
        elif choice == "5":
            meter_id = input("Meter ID: ").strip()
            print("\nMeter types: Electric, Natural Gas, Water, Fuel Oil (No. 2), Diesel, Propane")
            meter_type = input("Meter type: ").strip()
            months = int(input("Number of months (default 12): ").strip() or "12")
            poster.add_consumption_data(meter_id, meter_type, months)
        
        elif choice == "6":
            prop_id = input("Property ID: ").strip()
            meter_id = input("Meter ID: ").strip()
            poster.associate_meter_to_property(prop_id, meter_id)
        
        elif choice == "7":
            prop_id = input("Property ID: ").strip()
            print("\nProperty types: Office, Hotel, Data Center")
            prop_type = input("Property type: ").strip()
            poster.add_property_use_details(prop_id, prop_type)
        
        elif choice == "8":
            prop_id = input("Property ID: ").strip()
            new_name = input("New name (or press Enter to skip): ").strip()
            new_occ = input("New occupancy % (or press Enter to skip): ").strip()
            updates = {}
            if new_name:
                updates['name'] = new_name
            if new_occ:
                updates['occupancy'] = int(new_occ)
            poster.update_property(prop_id, updates)
        
        elif choice == "9":
            print("\n Exit!")
            break
        
        else:
            print(" Invalid choice")