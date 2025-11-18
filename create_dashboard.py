#!/usr/bin/env python3
"""
Create Dynatrace Dashboard for Data Ingestion Demo

This script uploads the dashboard configuration to your Dynatrace environment.

Usage:
    python create_dashboard.py
    python create_dashboard.py --url https://your-env.dynatrace.com --token dt0c01.xxx
"""

import argparse
import json
import os
import sys

try:
    import requests
except ImportError:
    print("Error: 'requests' library is required. Install it with: pip install requests")
    exit(1)


def create_dashboard(dt_url: str, dt_token: str, dashboard_file: str = "dashboard.json") -> bool:
    """
    Upload dashboard configuration to Dynatrace
    
    Args:
        dt_url: Dynatrace environment URL
        dt_token: Dynatrace API token
        dashboard_file: Path to dashboard JSON file
        
    Returns:
        True if successful, False otherwise
    """
    dt_url = dt_url.rstrip('/')
    
    # Read dashboard configuration
    try:
        with open(dashboard_file, 'r') as f:
            dashboard_config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: Dashboard file '{dashboard_file}' not found")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in dashboard file: {e}")
        return False
    
    print(f"📊 Creating dashboard: {dashboard_config['dashboardMetadata']['name']}")
    print(f"   Environment: {dt_url}")
    
    # Upload dashboard
    headers = {
        'Authorization': f'Api-Token {dt_token}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(
            f"{dt_url}/api/config/v1/dashboards",
            headers=headers,
            json=dashboard_config
        )
        response.raise_for_status()
        
        result = response.json()
        dashboard_id = result.get('id')
        
        print(f"✅ Dashboard created successfully!")
        print(f"   Dashboard ID: {dashboard_id}")
        print(f"   URL: {dt_url}/#dashboard;id={dashboard_id}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error creating dashboard: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"   Status code: {e.response.status_code}")
            try:
                error_detail = e.response.json()
                print(f"   Response: {json.dumps(error_detail, indent=2)}")
            except:
                print(f"   Response: {e.response.text}")
        return False


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Create Dynatrace dashboard for data ingestion demo',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use environment variables
  export DT_URL=https://abc12345.live.dynatrace.com
  export DT_TOKEN=dt0c01.xxx
  python create_dashboard.py
  
  # Use command-line arguments
  python create_dashboard.py --url https://abc12345.live.dynatrace.com --token dt0c01.xxx

Required API Token Permissions:
  - "Read configuration" (ReadConfig)
  - "Write configuration" (WriteConfig)
        """
    )
    
    parser.add_argument(
        '--url',
        type=str,
        default=os.getenv('DT_URL'),
        help='Dynatrace environment URL (or set DT_URL environment variable)'
    )
    
    parser.add_argument(
        '--token',
        type=str,
        default=os.getenv('DT_TOKEN'),
        help='Dynatrace API token (or set DT_TOKEN environment variable)'
    )
    
    parser.add_argument(
        '--file',
        type=str,
        default='dashboard.json',
        help='Path to dashboard JSON file (default: dashboard.json)'
    )
    
    args = parser.parse_args()
    
    # Validate inputs
    if not args.url:
        print("❌ Error: Dynatrace URL is required. Provide via --url or DT_URL environment variable.")
        return 1
    
    if not args.token:
        print("❌ Error: Dynatrace API token is required. Provide via --token or DT_TOKEN environment variable.")
        return 1
    
    print("🚀 Dynatrace Dashboard Creation Tool")
    print("=" * 60)
    
    success = create_dashboard(args.url, args.token, args.file)
    
    if success:
        print("\n🎉 Dashboard is ready to use!")
        print("\n💡 Next steps:")
        print("   1. Run the data ingestion script to populate the dashboard")
        print("   2. python ingest_data.py --types metrics,logs,events,business_events")
        return 0
    else:
        return 1


if __name__ == '__main__':
    sys.exit(main())
