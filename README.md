# Dynatrace Data Ingestion Demo

This project demonstrates various data ingestion options for Dynatrace, showcasing how to integrate external systems with the platform.

## Features

The `ingest_data.py` script can generate and ingest four types of data into Dynatrace:

- **Metrics** - Custom metrics via Metrics API v2
- **Logs** - Log entries via Logs API v2
- **Events** - Custom events via Events API v2
- **Business Events** - Business/CloudEvents via Business Events API

## Prerequisites

1. Python 3.7 or higher
2. A Dynatrace environment with an API token that has the following permissions:
   - **Ingest metrics** (`metrics.ingest`)
   - **Ingest logs** (`logs.ingest`)
   - **Ingest events** (`events.ingest`)
   - **Ingest business events** (`bizevents.ingest`)

## Setup

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set your Dynatrace credentials as environment variables:
   ```bash
   export DT_URL=https://your-environment-id.live.dynatrace.com
   export DT_TOKEN=dt0c01.your-api-token-here
   ```

   Or provide them via command-line arguments (see Usage below).

## Usage

### Basic Examples

Ingest all types of data (5 data points each):
```bash
python ingest_data.py --types metrics,logs,events,business_events
```

Ingest only metrics:
```bash
python ingest_data.py --types metrics
```

Ingest metrics with custom count:
```bash
python ingest_data.py --types metrics --count 20
```

Ingest logs and events:
```bash
python ingest_data.py --types logs,events --count 10
```

### Command-Line Arguments

```
--types <csv_list>    Required. Comma-separated list of data types to ingest.
                      Valid values: metrics, logs, events, business_events
                      Example: --types metrics,logs

--count <number>      Optional. Number of data points to generate per type.
                      Default: 5

--url <url>          Optional. Dynatrace environment URL.
                      Can also be set via DT_URL environment variable.

--token <token>      Optional. Dynatrace API token.
                      Can also be set via DT_TOKEN environment variable.
```

### Help

```bash
python ingest_data.py --help
```

## Data Samples

### Metrics
The script generates custom metrics such as:
- `custom.demo.cpu.usage`
- `custom.demo.memory.usage`
- `custom.demo.response.time`
- `custom.demo.request.count`
- `custom.demo.error.rate`

Each metric includes dimensions: environment, service, and region.

### Logs
Log entries include various severity levels (INFO, WARN, ERROR, DEBUG) with attributes:
- Service name
- Environment
- Host name
- Trace ID
- Log content

### Events
Custom events of different types:
- CUSTOM_DEPLOYMENT
- CUSTOM_CONFIGURATION
- CUSTOM_INFO
- CUSTOM_ANNOTATION

### Business Events
CloudEvents-compliant business events:
- Order placed
- Payment processed
- User registered
- Product viewed
- Cart abandoned

## Example Output

```
🚀 Dynatrace Data Ingestion Demo
   Environment: https://abc12345.live.dynatrace.com
   Data types: business_events, events, logs, metrics
   Count per type: 5
============================================================

📊 Generating and ingesting 5 metric data points...
  • custom.demo.cpu.usage: 45.23 ({'environment': 'production', 'service': 'demo-service-3', 'region': 'us-east'})
  • custom.demo.response.time: 1234.56 ({'environment': 'staging', 'service': 'demo-service-1', 'region': 'eu-central'})
  ...
✅ Successfully ingested 5 metrics

📝 Generating and ingesting 5 log entries...
  • [INFO] User login successful (service: demo-service-2)
  • [WARN] API rate limit warning (service: demo-service-4)
  ...
✅ Successfully ingested 5 logs

============================================================
📊 Ingestion Summary:
   Metrics: ✅ Success
   Logs: ✅ Success
   Events: ✅ Success
   Business Events: ✅ Success

🎉 All data ingestion operations completed successfully!
```

## Troubleshooting

### Authentication Errors
- Verify your `DT_URL` is correct (should not end with a trailing slash)
- Ensure your `DT_TOKEN` has the required permissions
- Check that the token is not expired

### API Errors
- Review the error messages in the output
- Verify your Dynatrace environment is accessible
- Check that the required APIs are enabled in your environment

### Missing Dependencies
If you see an error about missing `requests` library:
```bash
pip install requests
```

## Dashboard Visualization

### Creating the Dashboard

A pre-configured dashboard (`dashboard.json`) is included that visualizes all ingested data in a single view:

**Automated creation:**
```bash
python create_dashboard.py
```

**Manual import:**
1. Navigate to Dashboards in your Dynatrace environment
2. Click "Import"
3. Upload the `dashboard.json` file

### Dashboard Contents

The dashboard includes the following sections:

#### 📊 Metrics Visualization
- **CPU Usage** - Line chart by service and environment
- **Memory Usage** - Line chart by service and environment
- **Response Time** - Line chart by region
- **Request Count & Error Rate** - Dual-axis chart by environment

#### 📝 Log Analysis
- **Log Entries Table** - All logs with timestamp, level, message, service, environment, and host
- **Log Severity Distribution** - Pie chart showing log counts by severity (ERROR, WARN, INFO, DEBUG)
- **Log Activity Timeline** - Line chart showing log volume over time by service

#### 🎯 Events
- **Custom Events List** - Table of all custom events (deployments, configurations, etc.)

#### 💼 Business Events
- **Business Events Summary** - Overview of all business event types
- **Order Events** - Count and total amount of orders placed
- **Payment Events** - Payment distribution by payment method
- **User Activity** - Timeline of user registrations, product views, and cart abandonments
- **Full Business Events Table** - Detailed view of all business event data

### Required API Token Permissions for Dashboard Creation

To create the dashboard, your API token needs:
- **Read configuration** (`ReadConfig`)
- **Write configuration** (`WriteConfig`)

## API Documentation

For more information about Dynatrace APIs:
- [Metrics API v2](https://docs.dynatrace.com/docs/dynatrace-api/environment-api/metric-v2)
- [Logs API v2](https://docs.dynatrace.com/docs/dynatrace-api/environment-api/log-monitoring-v2)
- [Events API v2](https://docs.dynatrace.com/docs/dynatrace-api/environment-api/events-v2)
- [Business Events API](https://docs.dynatrace.com/docs/dynatrace-api/environment-api/business-events)
- [Dashboards API](https://docs.dynatrace.com/docs/dynatrace-api/configuration-api/dashboards-api)

## Complete Workflow

1. **Setup environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Set credentials:**
   ```bash
   export DT_URL=https://your-environment.live.dynatrace.com
   export DT_TOKEN=dt0c01.your-api-token
   ```

3. **Create dashboard:**
   ```bash
   python create_dashboard.py
   ```

4. **Ingest data:**
   ```bash
   python ingest_data.py --types metrics,logs,events,business_events --count 20
   ```

5. **View results:**
   - Open the dashboard URL provided by the create_dashboard script
   - Refresh to see newly ingested data
   - Adjust timeframe as needed (default: last 2 hours)

## License

This is a demonstration script for educational purposes.
