# Jenkins Dashboard

A comprehensive CI/CD pipeline analytics and monitoring dashboard built with Streamlit.

## Features

- **Real-time Jenkins Integration**: Fetches data directly from Jenkins API
- **Pipeline Analytics**: Comprehensive analysis of build performance, success rates, and trends
- **QA Dashboard**: Specialized view for QA pipelines with test result analysis
- **SwiftEnterprise Table**: Test execution metrics table similar to the SwiftEnterprise format with date filtering
- **Build Management**: Trigger builds and manage pipeline execution
- **Data Export**: Export data in various formats for further analysis

## SwiftEnterprise Table

The new SwiftEnterprise table provides a comprehensive view of test execution metrics across all components and modules:

### Features:
- **Date Filtering**: Select custom date ranges to view test execution data
- **Component Grouping**: Automatically groups jobs by component patterns (LM, PPM, LP, etc.)
- **Test Metrics**: Shows Pass/Fail counts, script counts, and execution time
- **Status Tracking**: Displays owner status (Active, Disabled, Decommissioned, WIP)
- **Export Functionality**: Download data as CSV for further analysis

### Component Patterns Supported:
- **LM**: Licensing Module standalone
- **PPM**: Project Portfolio Management
- **LP**: License Portal
- **RM**: Resource Manager
- **SE-ALL**: Service Enterprise (EWR, APM, BR)
- **SE-SM**: Service Manager
- **Nimble-E2E**: End-to-end testing
- **TS**: Test Suite
- **Onboarding**: Onboarding module
- **Collab**: Collaboration module
- **Blox**: Blox module

### Usage:
1. Navigate to the "🧪 QA Dashboard" tab
2. Click on the "🚀 SwiftEnterprise" sub-tab
3. Select your desired date range using the date pickers
4. Click "🔄 Apply Date Filter" to update the view
5. Use the "📥 Download CSV" button to export the data

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables in `.env` file
4. Run: `streamlit run main.py`

## Docker

### Build and run with Docker

```bash
docker build -t jenkins-dashboard .
docker run --rm -p 8501:8501 \
  -e JENKINS_USER=your_user \
  -e JENKINS_TOKEN=your_token \
  -e JENKINS_BASE_URL=https://jenkins.example.com \
  -v $(pwd)/db:/app/db \
  jenkins-dashboard
```

### Using docker-compose

1. Ensure your `.env` in project root has required variables:

```env
JENKINS_USER=...
JENKINS_TOKEN=...
JENKINS_BASE_URL=...
```

2. Start:

```bash
docker-compose up --build
```

App will be available at http://localhost:8501

## Configuration

Set the following environment variables:
- `JENKINS_USER`: Jenkins username
- `JENKINS_TOKEN`: Jenkins API token
- `JENKINS_BASE_URL`: Jenkins base URL

## Usage

1. Start the application
2. Configure Jenkins connection
3. Sync data from Jenkins
4. Explore the dashboard tabs for different insights
5. Use the SwiftEnterprise table for test execution analysis

## License

MIT License
