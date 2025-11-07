"""
National Parks Service Data Collector for Google Colab
This script collects park data from the NPS API and saves it to a Google Sheet.

SETUP INSTRUCTIONS:
1. Run this in Google Colab
2. Paste your NPS API key in the API_KEY variable below
3. Paste your Google Sheet URL in the SHEET_URL variable below
4. Run all cells
"""

# ============================================================================
# IMPORTS
# ============================================================================
import requests
import pandas as pd
import gspread
from google.colab import auth
from google.auth import default

# ============================================================================
# CONFIGURATION - PASTE YOUR VALUES HERE
# ============================================================================

# PASTE YOUR NPS API KEY HERE (get one at https://www.nps.gov/subjects/developer/get-started.htm)
API_KEY = "8LGPyhmKafAEY46yScTLCMKuDSfIhNS48ZHRZjA1"

# PASTE YOUR GOOGLE SHEET URL HERE (must have edit access)
SHEET_URL = "https://docs.google.com/spreadsheets/d/1bS3zvTET3wFnWGBBZbdTfsLm-2G81xuUunk33a-c9IM/edit?usp=sharing"

# ============================================================================
# AUTHENTICATION
# ============================================================================

print("🔐 Authenticating with Google...")
auth.authenticate_user()
creds, _ = default()
gc = gspread.authorize(creds)
print("✅ Google authentication successful!")

# ============================================================================
# FETCH DATA FROM NPS API
# ============================================================================

print("\n🌲 Fetching National Parks data from NPS API...")

# API endpoint
url = "https://developer.nps.gov/api/v1/parks"

# Parameters - limit to 50 parks
params = {
    "api_key": API_KEY,
    "limit": 50
}

try:
    # Make API request
    response = requests.get(url, params=params)
    response.raise_for_status()  # Raise error for bad status codes

    # Parse JSON response
    data = response.json()

    print(f"✅ Successfully fetched data for {len(data['data'])} parks!")

except requests.exceptions.RequestException as e:
    print(f"❌ Error fetching data from NPS API: {e}")
    raise

# ============================================================================
# EXTRACT PARK DATA
# ============================================================================

print("\n📊 Extracting park information...")

parks_list = []

for park in data['data']:
    park_info = {
        'fullName': park.get('fullName', 'N/A'),
        'states': park.get('states', 'N/A'),
        'description': park.get('description', 'N/A'),
        'acres': park.get('acres', 'N/A'),
        'designation': park.get('designation', 'N/A')
    }
    parks_list.append(park_info)

print(f"✅ Extracted data for {len(parks_list)} parks!")

# ============================================================================
# CREATE DATAFRAME
# ============================================================================

print("\n📋 Creating DataFrame...")

df = pd.DataFrame(parks_list)

# Display preview
print("\nPreview of collected data:")
print(df.head())
print(f"\nTotal rows: {len(df)}")
print(f"Columns: {', '.join(df.columns)}")

# ============================================================================
# WRITE TO GOOGLE SHEET
# ============================================================================

print("\n📝 Writing data to Google Sheet...")

try:
    # Open the Google Sheet
    sheet = gc.open_by_url(SHEET_URL)

    # Get the first worksheet (or create one)
    try:
        worksheet = sheet.get_worksheet(0)
    except:
        worksheet = sheet.add_worksheet(title="NPS Parks Data", rows=100, cols=10)

    # Clear existing data
    worksheet.clear()

    # Convert DataFrame to list of lists for gspread
    data_to_write = [df.columns.tolist()] + df.values.tolist()

    # Write data to sheet
    worksheet.update(data_to_write, value_input_option='RAW')

    print(f"✅ Successfully wrote {len(df)} parks to Google Sheet!")
    print(f"📊 Sheet URL: {SHEET_URL}")

except Exception as e:
    print(f"❌ Error writing to Google Sheet: {e}")
    print("Make sure:")
    print("  1. The SHEET_URL is correct")
    print("  2. You have edit access to the sheet")
    print("  3. You've authenticated with Google")
    raise

# ============================================================================
# COMPLETION
# ============================================================================

print("\n✨ Data collection complete!")
print(f"📌 Total parks collected: {len(df)}")
print(f"📌 Fields collected: {', '.join(df.columns)}")
print(f"📌 View your data: {SHEET_URL}")
