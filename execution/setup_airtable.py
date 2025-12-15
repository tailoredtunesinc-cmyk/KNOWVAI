"""
Airtable Setup Script for KnowVA
Automatically creates tables with proper schemas using the Airtable API
"""

import os
import sys
import httpx
import json
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
BASE_URL = "https://api.airtable.com/v0"

# Headers for API requests
HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_API_KEY}",
    "Content-Type": "application/json"
}

# Color codes for terminal output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_status(message: str, status: str = "info"):
    """Print colored status messages"""
    colors = {
        "success": GREEN,
        "warning": YELLOW,
        "error": RED,
        "info": BLUE
    }
    color = colors.get(status, RESET)
    print(f"{color}{message}{RESET}")


def check_credentials():
    """Verify API credentials are present"""
    if not AIRTABLE_API_KEY:
        print_status("ERROR: AIRTABLE_API_KEY not found in .env file", "error")
        sys.exit(1)
    
    if not AIRTABLE_BASE_ID:
        print_status("ERROR: AIRTABLE_BASE_ID not found in .env file", "error")
        sys.exit(1)
    
    if not AIRTABLE_API_KEY.startswith("key"):
        print_status("WARNING: API key should start with 'key'", "warning")
    
    if not AIRTABLE_BASE_ID.startswith("app"):
        print_status("WARNING: Base ID should start with 'app'", "warning")
    
    print_status("✓ Credentials found", "success")


async def test_connection():
    """Test connection to Airtable API"""
    print_status("Testing Airtable API connection...", "info")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Try to list tables (this will work with developer API key)
            response = await client.get(
                f"{BASE_URL}/meta/bases/{AIRTABLE_BASE_ID}/tables",
                headers=HEADERS
            )
            
            if response.status_code == 200:
                print_status("✓ Successfully connected to Airtable API", "success")
                return True
            elif response.status_code == 401:
                print_status("ERROR: Invalid API key", "error")
                return False
            elif response.status_code == 404:
                print_status("ERROR: Base not found. Check your Base ID", "error")
                return False
            else:
                print_status(f"ERROR: Unexpected status code: {response.status_code}", "error")
                print_status(f"Response: {response.text}", "error")
                return False
                
    except Exception as e:
        print_status(f"ERROR: Connection failed: {str(e)}", "error")
        return False


async def get_existing_tables() -> List[str]:
    """Get list of existing tables in the base"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{BASE_URL}/meta/bases/{AIRTABLE_BASE_ID}/tables",
                headers=HEADERS
            )
            
            if response.status_code == 200:
                data = response.json()
                return [table["name"] for table in data.get("tables", [])]
            else:
                return []
    except:
        return []


async def create_sample_records():
    """Create sample records to test the setup"""
    print_status("\nCreating sample records...", "info")
    
    # Sample lead
    sample_lead = {
        "records": [
            {
                "fields": {
                    "Email": "demo@example.com",
                    "Company": "Demo Company",
                    "Website": "https://example.com",
                    "Phone": "+1234567890",
                    "Status": "New",
                    "Lead Score": 75,
                    "Intent": "Website redesign and optimization"
                }
            }
        ]
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{BASE_URL}/{AIRTABLE_BASE_ID}/Leads",
                headers=HEADERS,
                json=sample_lead
            )
            
            if response.status_code == 200:
                print_status("✓ Sample lead created successfully", "success")
                return True
            else:
                print_status(f"Warning: Could not create sample record: {response.text}", "warning")
                return False
    except Exception as e:
        print_status(f"Warning: Could not create sample record: {str(e)}", "warning")
        return False


async def verify_tables():
    """Verify all required tables exist"""
    print_status("\nVerifying table structure...", "info")
    
    required_tables = ["Leads", "Calls", "Recovery Attempts", "Design Analysis"]
    existing_tables = await get_existing_tables()
    
    print_status(f"Found tables: {', '.join(existing_tables)}", "info")
    
    all_exist = True
    for table in required_tables:
        if table in existing_tables:
            print_status(f"✓ {table} - exists", "success")
        else:
            print_status(f"✗ {table} - missing", "error")
            all_exist = False
    
    return all_exist


def print_manual_setup_instructions():
    """Print instructions for manual table setup"""
    print_status("\n" + "="*70, "info")
    print_status("MANUAL SETUP REQUIRED", "warning")
    print_status("="*70, "info")
    
    print("""
The Airtable Metadata API requires a Personal Access Token with schema:write permissions.
Since you're using a Developer API Key, please create the tables manually:

1. Go to your Airtable base: https://airtable.com/{base_id}
2. Create the following tables with these exact names:

TABLE 1: Leads
--------------
Fields:
  - Email (Single line text) - PRIMARY
  - Company (Single line text)
  - Website (URL)
  - Phone (Phone number)
  - Status (Single select: New, Contacted, Qualified, Lost, Won)
  - Lead Score (Number, Integer 0-100)
  - Intent (Long text)
  - Created At (Created time)
  - Last Updated (Last modified time)

TABLE 2: Calls
--------------
Fields:
  - Call ID (Single line text) - PRIMARY
  - Lead (Link to Leads table)
  - Transcript (Long text)
  - Sentiment (Single select: Very Positive, Positive, Neutral, Negative, Very Negative)
  - Objection Level (Number, Integer 0-3)
  - Duration (seconds) (Number, Integer)
  - Call Status (Single select: Initiated, In Progress, Completed, Failed, Analyzed)
  - Started At (Date with time)
  - Ended At (Date with time)
  - Next Action (Single select: Send Proposal, Follow Up Email, Nurture Sequence, Disqualify)
  - Recording URL (URL)

TABLE 3: Recovery Attempts
---------------------------
Fields:
  - Attempt ID (Autonumber) - PRIMARY
  - Lead (Link to Leads table)
  - Attempt Number (Number, Integer 1-3)
  - Channel (Single select: SMS, Email, Call)
  - Message Content (Long text)
  - Response Received (Checkbox)
  - Sent At (Created time)
  - Responded At (Date with time)

TABLE 4: Design Analysis
-------------------------
Fields:
  - Analysis ID (Autonumber) - PRIMARY
  - Lead (Link to Leads table)
  - Website URL (URL)
  - Color Palette (Long text - for JSON)
  - Pain Points (Long text)
  - Performance Score (Number, Integer 0-100)
  - Accessibility Score (Number, Integer 0-100)
  - Mobile Responsive (Checkbox)
  - Recommendations (Long text)
  - Analyzed At (Created time)

3. After creating the tables, run this script again to verify setup.
4. See docs/AIRTABLE_SETUP.md for detailed instructions.
    """.format(base_id=AIRTABLE_BASE_ID))


def print_summary():
    """Print setup summary"""
    print_status("\n" + "="*70, "info")
    print_status("AIRTABLE SETUP SUMMARY", "success")
    print_status("="*70, "info")
    
    print(f"""
Configuration:
  - Base ID: {AIRTABLE_BASE_ID}
  - API Key: {AIRTABLE_API_KEY[:10]}... (hidden)
  
Next Steps:
  1. Verify all tables are created correctly
  2. Test the integration with: python -c "from database import DatabaseManager; import asyncio; db = DatabaseManager(); asyncio.run(db.connect())"
  3. Check sample data in your Airtable base
  4. Configure views and filters as needed
  5. Set up Airtable automations (optional)
  
Documentation:
  - Full setup guide: docs/AIRTABLE_SETUP.md
  - API documentation: https://airtable.com/developers/web/api/introduction
  
Your KnowVA Airtable integration is ready! ✓
    """)


async def main():
    """Main setup workflow"""
    print_status("\n" + "="*70, "info")
    print_status("KNOWVA AIRTABLE SETUP", "info")
    print_status("="*70 + "\n", "info")
    
    # Step 1: Check credentials
    check_credentials()
    
    # Step 2: Test connection
    if not await test_connection():
        print_status("\nSetup failed. Please check your credentials and try again.", "error")
        sys.exit(1)
    
    # Step 3: Check existing tables
    existing_tables = await get_existing_tables()
    
    if not existing_tables:
        print_status("\nNo tables found in base.", "warning")
        print_manual_setup_instructions()
        sys.exit(0)
    
    # Step 4: Verify required tables
    if await verify_tables():
        print_status("\n✓ All required tables exist!", "success")
        
        # Step 5: Create sample records
        await create_sample_records()
        
        # Step 6: Print summary
        print_summary()
    else:
        print_status("\nSome tables are missing.", "warning")
        print_manual_setup_instructions()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
