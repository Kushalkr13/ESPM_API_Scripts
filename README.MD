# ENERGY STAR Portfolio Manager API Exploration

This repository contains a comprehensive collection of Python scripts for interacting with the ENERGY STAR Portfolio Manager (ESPM) API. These tools help developers test, debug, and integrate with the ESPM web services for building energy management and benchmarking.


## Overview

The ENERGY STAR Portfolio Manager API allows you to programmatically manage building properties, meters, consumption data, and retrieve ENERGY STAR scores. This collection provides both diagnostic tools and comprehensive API testing suites.


##  Prerequisites

### Required Software
- Python 3.6 or higher
- Internet connection
- ENERGY STAR Portfolio Manager account

### Account Requirements
- Active ENERGY STAR Portfolio Manager account(TEST Account)
- API access enabled in account settings
- Test environment access (recommended for development)

## Setup

1. **Clone or download this repository**
2. **Install dependencies**:
   ```bash
   pip install requests python-dateutil
   ```
3. **Enable API access** in your Portfolio Manager account:
   - Log into [Portfolio Manager](https://portfoliomanager.energystar.gov/pmtest)
   - Go to Account Settings → Software Development tab
   - Enable "Will this account be used to test web services?"
   - Click "Start Using the Test Environment"

## Scripts Overview

### Authentication & Diagnostics

#### `Auth_checker_V1.py` - Basic Credential Diagnostic
- **Purpose**: Simple credential testing for both TEST and LIVE environments
- **Features**: 
  - Tests authentication against both environments
  - Provides detailed error analysis
  - Common troubleshooting tips
- **Best for**: Quick credential verification

#### `Auth_checker_V2.py` - Interactive Test Script
- **Purpose**: Comprehensive authentication testing with additional API calls
- **Features**:
  - Environment selection (TEST/LIVE)
  - Account information retrieval
  - Property list testing
  - Data exchange settings verification
- **Best for**: Thorough authentication validation

### Data Management

#### `date_conflict_resolver.py` - Meter Date Cleanup Tool
- **Purpose**: Analyzes and fixes date mismatches between meter activation and consumption data
- **Features**:
  - Identifies date gaps and overlaps
  - Automatically fixes meter firstBillDate
  - Prevents ENERGY STAR scoring issues
- **Best for**: Resolving date-related scoring problems

### API Testing Suites

#### `ESPM_GET_V1.py` - Comprehensive GET Operations
- **Purpose**: Complete testing suite for all READ operations
- **Features**:
  - Tests ALL properties and meters automatically
  - Comprehensive property and meter analysis
  - Metrics and scoring verification
  - Portfolio summary generation
- **Best for**: Complete API validation and data exploration

#### `ESPM_GET_V2.py` - Interactive GET Operations
- **Purpose**: User-friendly interface for retrieving ESPM data
- **Features**:
  - Menu-driven interface
  - Individual operation testing
  - Detailed data formatting
  - Complete property reports
- **Best for**: Interactive data exploration and debugging

### Data Creation

#### `ESPM_POST_V1.py` - Property Creator
- **Purpose**: Creates complete test properties with proper data
- **Features**:
  - Automatic property creation
  - Meter setup with correct dates
  - 12 months of consumption data
  - Property use details for scoring
- **Best for**: Creating test data for development

#### `ESPM_POST_V2.py` - Comprehensive POST Operations
- **Purpose**: Complete suite for all CREATE and UPDATE operations
- **Features**:
  - Property creation and updates
  - Multiple meter types support
  - Consumption data management
  - Meter associations
  - Complete workflow automation
- **Best for**: Full data management and property setup

##  Usage Guide

### Quick Start

1. **Test your credentials**:
   ```bash
   python Auth_checker_V1.py
   ```

2. **Create a test property**:
   ```bash
   python ESPM_POST_V1.py
   ```

3. **Test all API operations**:
   ```bash
   python ESPM_GET_V1.py
   ```

##  API Environments

### Test Environment (Recommended)
- **URL**: `https://portfoliomanager.energystar.gov/wstest`
- **Web UI**: `https://portfoliomanager.energystar.gov/pmtest`
- **Purpose**: Development and testing
- **Data**: Safe to create/modify test data

### Live Environment (Production)
- **URL**: `https://portfoliomanager.energystar.gov/ws`
- **Web UI**: `https://portfoliomanager.energystar.gov/pm`
- **Purpose**: Production use
- **Data**: Real building data - use with caution

##  Common Issues & Solutions

### Authentication Problems

#### 401 - Invalid Credentials
- **Check**: Username and password are correct (case-sensitive)
- **Verify**: Account is activated via email link
- **Test**: Log into web UI first to confirm credentials

#### 403 - Access Forbidden
- **Solution**: Enable API access in Account Settings
- **Steps**: Account Settings → Software Development → Enable API access
- **Wait**: 2-5 minutes after enabling

### Data Issues

#### Date Gap Warnings
- **Cause**: Meter firstBillDate doesn't match consumption data start
- **Solution**: Use `date_conflict_resolver.py` to fix automatically
- **Prevention**: Always set meter dates to match data ranges

#### No ENERGY STAR Score
- **Requirements**: 12 consecutive months of data + property use details
- **Check**: Use "Reasons for No Score" endpoint
- **Common Issues**: Missing natural gas meter, unassociated meters, insufficient data

### API Rate Limits
- **Limit**: ~100 requests per minute
- **Solution**: Scripts include automatic delays (0.3-0.5 seconds)
- **Monitor**: Watch for 429 status codes

##  Additional Resources

- [ENERGY STAR Portfolio Manager API Documentation](https://portfoliomanager.energystar.gov/webservices/home)
- [API Reference Guide](https://portfoliomanager.energystar.gov/webservices/home/api/reference)
- [Support Portal](https://energystar.my.site.com/PortfolioManager/s/contactsupport)
- [Web UI Login](https://portfoliomanager.energystar.gov/pmtest)

## Notes

- All scripts default to the TEST environment for safety
- Scripts include comprehensive error handling and user guidance
- Data created in TEST environment is safe for experimentation
- Production use requires careful consideration of data integrity
- ENERGY STAR scores typically take 1-4 hours to calculate after setup

##  Contributing

This collection is designed to help developers work with the ESPM API more effectively. Feel free to:

- Report issues or bugs
- Suggest improvements
- Add new functionality
- Share your own ESPM API tools

##  Disclaimer

These tools are provided as-is for educational and development purposes. Always test thoroughly in the TEST environment before using in production. The authors are not responsible for any data loss or issues arising from the use of these scripts.
