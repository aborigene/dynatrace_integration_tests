#!/usr/bin/env python3
"""
Dynatrace Data Ingestion Demo Script

This script demonstrates various data ingestion options into Dynatrace:
- Metrics (via Metrics API v2)
- Logs (via Logs API v2)
- Events (via Events API v2)
- Business Events (via Business Events API)

Usage:
    python ingest_data.py --types metrics,logs,events,business_events
    python ingest_data.py --types metrics --count 10
"""

import argparse
import json
import random
import time
from datetime import datetime, timedelta
from typing import List
import os

# Try to import requests, provide helpful message if not available
try:
    import requests
except ImportError:
    print("Error: 'requests' library is required. Install it with: pip install requests")
    exit(1)


class DynatraceDataIngestion:
    """Handles data ingestion to Dynatrace"""
    
    def __init__(self, dt_url: str, dt_token: str):
        """
        Initialize Dynatrace connection
        
        Args:
            dt_url: Dynatrace environment URL (e.g., https://abc12345.live.dynatrace.com)
            dt_token: Dynatrace API token with appropriate permissions
        """
        self.dt_url = dt_url.rstrip('/')
        self.dt_token = dt_token
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Api-Token {self.dt_token}',
            'Content-Type': 'application/json'
        })
    
    def generate_metrics(self, count: int = 5) -> List[dict]:
        """
        Generate random metric data
        
        Args:
            count: Number of metric data points to generate
            
        Returns:
            List of metric data points
        """
        metrics = []
        metric_keys = [
            'custom.demo.cpu.usage',
            'custom.demo.memory.usage',
            'custom.demo.response.time',
            'custom.demo.request.count',
            'custom.demo.error.rate'
        ]
        
        for _ in range(count):
            metric_key = random.choice(metric_keys)
            timestamp = int(time.time() * 1000)  # Current time in milliseconds
            
            # Generate appropriate values based on metric type
            if 'usage' in metric_key or 'rate' in metric_key:
                value = round(random.uniform(0, 100), 2)
            elif 'time' in metric_key:
                value = round(random.uniform(50, 5000), 2)
            else:
                value = random.randint(1, 1000)
            
            metrics.append({
                'metric_key': metric_key,
                'timestamp': timestamp,
                'value': value,
                'dimensions': {
                    'environment': random.choice(['production', 'staging', 'development']),
                    'service': f'demo-service-{random.randint(1, 5)}',
                    'region': random.choice(['us-east', 'us-west', 'eu-central', 'ap-south'])
                }
            })
        
        return metrics
    
    def ingest_metrics(self, count: int = 5) -> bool:
        """
        Ingest metrics into Dynatrace
        
        Args:
            count: Number of metrics to generate and ingest
            
        Returns:
            True if successful, False otherwise
        """
        print(f"\n📊 Generating and ingesting {count} metric data points...")
        
        metrics = self.generate_metrics(count)
        
        # Format for Dynatrace Metrics API v2
        payload_lines = []
        for metric in metrics:
            dimensions = ','.join([f'{k}={v}' for k, v in metric['dimensions'].items()])
            line = f"{metric['metric_key']},{dimensions} {metric['value']} {metric['timestamp']}"
            payload_lines.append(line)
            print(f"  • {metric['metric_key']}: {metric['value']} ({metric['dimensions']})")
        
        payload = '\n'.join(payload_lines)
        
        try:
            response = self.session.post(
                f"{self.dt_url}/api/v2/metrics/ingest",
                data=payload,
                headers={'Content-Type': 'text/plain; charset=utf-8'}
            )
            response.raise_for_status()
            print(f"✅ Successfully ingested {count} metrics")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Error ingesting metrics: {e}")
            if hasattr(e.response, 'text'):
                print(f"   Response: {e.response.text}")
            return False
    
    def generate_logs(self, count: int = 5) -> List[dict]:
        """
        Generate random log data
        
        Args:
            count: Number of log entries to generate
            
        Returns:
            List of log entries
        """
        logs = []
        log_levels = ['INFO', 'WARN', 'ERROR', 'DEBUG']
        log_messages = [
            'User login successful',
            'Database connection established',
            'Cache miss for key',
            'Request processed successfully',
            'Configuration loaded',
            'Service health check passed',
            'Background job completed',
            'API rate limit warning',
            'Disk space running low',
            'Memory usage within normal range'
        ]
        
        for _ in range(count):
            timestamp = datetime.utcnow().isoformat() + 'Z'
            level = random.choice(log_levels)
            message = random.choice(log_messages)
            
            logs.append({
                'timestamp': timestamp,
                'level': level,
                'content': message,
                'service': f'demo-service-{random.randint(1, 5)}',
                'environment': random.choice(['production', 'staging', 'development']),
                'host': f'host-{random.randint(1, 10)}',
                'trace_id': f'trace-{random.randint(100000, 999999)}'
            })
        
        return logs
    
    def ingest_logs(self, count: int = 5) -> bool:
        """
        Ingest logs into Dynatrace
        
        Args:
            count: Number of logs to generate and ingest
            
        Returns:
            True if successful, False otherwise
        """
        print(f"\n📝 Generating and ingesting {count} log entries...")
        
        logs = self.generate_logs(count)
        
        # Format for Dynatrace Logs API v2
        payload = []
        for log in logs:
            entry = {
                'content': log['content'],
                'status': log['level'],
                'timestamp': log['timestamp'],
                'log.source': 'demo-script',
                'service.name': log['service'],
                'environment': log['environment'],
                'host.name': log['host'],
                'trace_id': log['trace_id']
            }
            payload.append(entry)
            print(f"  • [{log['level']}] {log['content']} (service: {log['service']})")
        
        try:
            response = self.session.post(
                f"{self.dt_url}/api/v2/logs/ingest",
                json=payload
            )
            response.raise_for_status()
            print(f"✅ Successfully ingested {count} logs")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Error ingesting logs: {e}")
            if hasattr(e.response, 'text'):
                print(f"   Response: {e.response.text}")
            return False
    
    def generate_events(self, count: int = 5) -> List[dict]:
        """
        Generate random event data
        
        Args:
            count: Number of events to generate
            
        Returns:
            List of events
        """
        events = []
        event_types = [
            'CUSTOM_DEPLOYMENT',
            'CUSTOM_CONFIGURATION',
            'CUSTOM_INFO',
            'CUSTOM_ANNOTATION'
        ]
        
        for _ in range(count):
            event_type = random.choice(event_types)
            start_time = int(time.time() * 1000)
            
            events.append({
                'eventType': event_type,
                'title': f'Demo {event_type.replace("CUSTOM_", "").title()} Event',
                'description': f'This is a demo {event_type} event generated at {datetime.now().isoformat()}',
                'startTime': start_time,
                'properties': {
                    'service': f'demo-service-{random.randint(1, 5)}',
                    'environment': random.choice(['production', 'staging', 'development']),
                    'version': f'v{random.randint(1, 5)}.{random.randint(0, 9)}.{random.randint(0, 9)}',
                    'triggered_by': 'demo-script'
                }
            })
        
        return events
    
    def ingest_events(self, count: int = 5) -> bool:
        """
        Ingest events into Dynatrace
        
        Args:
            count: Number of events to generate and ingest
            
        Returns:
            True if successful, False otherwise
        """
        print(f"\n🎯 Generating and ingesting {count} events...")
        
        events = self.generate_events(count)
        
        success_count = 0
        for event in events:
            print(f"  • {event['eventType']}: {event['title']}")
            try:
                response = self.session.post(
                    f"{self.dt_url}/api/v2/events/ingest",
                    json=event
                )
                response.raise_for_status()
                success_count += 1
            except requests.exceptions.RequestException as e:
                print(f"    ❌ Error ingesting event: {e}")
                if hasattr(e.response, 'text'):
                    print(f"       Response: {e.response.text}")
        
        if success_count == count:
            print(f"✅ Successfully ingested {count} events")
            return True
        else:
            print(f"⚠️  Ingested {success_count}/{count} events")
            return False
    
    def generate_business_events(self, count: int = 5) -> List[dict]:
        """
        Generate random business event data
        
        Args:
            count: Number of business events to generate
            
        Returns:
            List of business events
        """
        events = []
        event_types = [
            'com.demo.order.placed',
            'com.demo.payment.processed',
            'com.demo.user.registered',
            'com.demo.product.viewed',
            'com.demo.cart.abandoned'
        ]
        
        for _ in range(count):
            event_type = random.choice(event_types)
            timestamp = datetime.utcnow().isoformat() + 'Z'
            
            # Generate event-specific data
            if 'order' in event_type:
                data = {
                    'order_id': f'ORD-{random.randint(10000, 99999)}',
                    'customer_id': f'CUST-{random.randint(1000, 9999)}',
                    'amount': round(random.uniform(10, 500), 2),
                    'currency': 'USD',
                    'items': random.randint(1, 5)
                }
            elif 'payment' in event_type:
                data = {
                    'transaction_id': f'TXN-{random.randint(100000, 999999)}',
                    'amount': round(random.uniform(10, 500), 2),
                    'currency': 'USD',
                    'payment_method': random.choice(['credit_card', 'paypal', 'bank_transfer'])
                }
            elif 'user' in event_type:
                data = {
                    'user_id': f'USER-{random.randint(1000, 9999)}',
                    'email': f'user{random.randint(1, 1000)}@example.com',
                    'signup_source': random.choice(['web', 'mobile', 'api'])
                }
            elif 'product' in event_type:
                data = {
                    'product_id': f'PROD-{random.randint(100, 999)}',
                    'category': random.choice(['electronics', 'clothing', 'books', 'home']),
                    'price': round(random.uniform(10, 500), 2)
                }
            else:  # cart abandoned
                data = {
                    'cart_id': f'CART-{random.randint(10000, 99999)}',
                    'items': random.randint(1, 5),
                    'total_value': round(random.uniform(20, 300), 2)
                }
            
            events.append({
                'specversion': '1.0',
                'id': f'event-{random.randint(100000, 999999)}',
                'source': 'demo-script',
                'type': event_type,
                'datacontenttype': 'application/json',
                'time': timestamp,
                'data': data
            })
        
        return events
    
    def ingest_business_events(self, count: int = 5) -> bool:
        """
        Ingest business events into Dynatrace
        
        Args:
            count: Number of business events to generate and ingest
            
        Returns:
            True if successful, False otherwise
        """
        print(f"\n💼 Generating and ingesting {count} business events...")
        
        events = self.generate_business_events(count)
        
        for event in events:
            print(f"  • {event['type']}: {json.dumps(event['data'])}")
        
        try:
            response = self.session.post(
                f"{self.dt_url}/api/v2/bizevents/ingest",
                json=events
            )
            response.raise_for_status()
            print(f"✅ Successfully ingested {count} business events")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Error ingesting business events: {e}")
            if hasattr(e.response, 'text'):
                print(f"   Response: {e.response.text}")
            return False


def main():
    """Main function to handle CLI arguments and orchestrate data ingestion"""
    
    parser = argparse.ArgumentParser(
        description='Demonstrate Dynatrace data ingestion capabilities',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Ingest all types of data (5 of each by default)
  python ingest_data.py --types metrics,logs,events,business_events
  
  # Ingest only metrics with custom count
  python ingest_data.py --types metrics --count 10
  
  # Ingest logs and events
  python ingest_data.py --types logs,events
  
  # Use environment variables for credentials
  export DT_URL=https://abc12345.live.dynatrace.com
  export DT_TOKEN=dt0c01.xxx
  python ingest_data.py --types metrics,logs

Required Permissions for API Token:
  - Metrics: "Ingest metrics" (metrics.ingest)
  - Logs: "Ingest logs" (logs.ingest)
  - Events: "Ingest events" (events.ingest)
  - Business Events: "Ingest business events" (bizevents.ingest)
        """
    )
    
    parser.add_argument(
        '--types',
        type=str,
        required=True,
        help='Comma-separated list of data types to ingest: metrics,logs,events,business_events'
    )
    
    parser.add_argument(
        '--count',
        type=int,
        default=5,
        help='Number of data points to generate for each type (default: 5)'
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
    
    args = parser.parse_args()
    
    # Validate inputs
    if not args.url:
        print("❌ Error: Dynatrace URL is required. Provide via --url or DT_URL environment variable.")
        return 1
    
    if not args.token:
        print("❌ Error: Dynatrace API token is required. Provide via --token or DT_TOKEN environment variable.")
        return 1
    
    # Parse data types
    valid_types = {'metrics', 'logs', 'events', 'business_events'}
    requested_types = set([t.strip().replace(' ', '_') for t in args.types.lower().split(',')])
    
    invalid_types = requested_types - valid_types
    if invalid_types:
        print(f"❌ Error: Invalid data types: {', '.join(invalid_types)}")
        print(f"   Valid types are: {', '.join(sorted(valid_types))}")
        return 1
    
    # Initialize ingestion client
    print(f"🚀 Dynatrace Data Ingestion Demo")
    print(f"   Environment: {args.url}")
    print(f"   Data types: {', '.join(sorted(requested_types))}")
    print(f"   Count per type: {args.count}")
    print("=" * 60)
    
    client = DynatraceDataIngestion(args.url, args.token)
    
    # Ingest data based on requested types
    results = {}
    
    if 'metrics' in requested_types:
        results['metrics'] = client.ingest_metrics(args.count)
    
    if 'logs' in requested_types:
        results['logs'] = client.ingest_logs(args.count)
    
    if 'events' in requested_types:
        results['events'] = client.ingest_events(args.count)
    
    if 'business_events' in requested_types:
        results['business_events'] = client.ingest_business_events(args.count)
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Ingestion Summary:")
    for data_type, success in results.items():
        status = "✅ Success" if success else "❌ Failed"
        print(f"   {data_type.replace('_', ' ').title()}: {status}")
    
    all_success = all(results.values())
    if all_success:
        print("\n🎉 All data ingestion operations completed successfully!")
        return 0
    else:
        print("\n⚠️  Some data ingestion operations failed. Check the logs above for details.")
        return 1


if __name__ == '__main__':
    exit(main())
