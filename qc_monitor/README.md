# Quality Control Monitoring System

A comprehensive Statistical Process Control (SPC) system for manufacturing quality control, featuring real-time monitoring, control charts, process capability analysis, and automated alerting.

## Features

### 📊 Statistical Process Control
- **Control Charts**: X-bar & R, X-bar & S, Individual & Moving Range, p-charts, c-charts
- **Western Electric Rules**: Complete implementation of all 8 rules for out-of-control detection
- **Real-time Monitoring**: Live updates and automated analysis

### 🎯 Process Capability Analysis
- **Capability Indices**: Cp, Cpk, Pp, Ppk, Cpm calculations
- **Sigma Level Analysis**: Process sigma level and DPMO calculations
- **Distribution Analysis**: Process distribution visualization and analysis

### 📈 Interactive Visualizations
- **Control Charts**: Interactive Plotly-based charts with zoom, pan, and hover details
- **Histograms**: Process distribution with specification limits
- **Trend Analysis**: Time-based trend charts with regression lines
- **Pareto Charts**: Defect analysis and prioritization

### 🔍 Data Management
- **Multi-format Import**: CSV, Excel (.xlsx, .xls) support
- **Data Validation**: Comprehensive data quality checks
- **Database Storage**: SQLite-based data storage with indexing
- **Export Capabilities**: Multiple export formats for reporting

### 🚨 Alert System
- **Automated Detection**: Real-time out-of-control condition detection
- **Prioritized Alerts**: Severity-based alert classification
- **Historical Logging**: Complete alert history and acknowledgment

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup
1. **Clone or download the project**
   ```bash
   # Navigate to the project directory
   cd qc_monitor
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run main.py
   ```

4. **Access the application**
   - Open your web browser
   - Navigate to `http://localhost:8501`

## Quick Start Guide

### 1. Import Data
- Navigate to **Data Import** tab
- Upload CSV or Excel files with measurement data
- Or generate sample data for testing

### 2. Create Control Charts
- Go to **Control Charts** tab
- Select product line and measurement type
- Choose chart type (X-bar & R, Individuals, etc.)
- Generate interactive control charts

### 3. Analyze Process Capability
- Visit **Process Capability** tab
- Set specification limits
- View Cp, Cpk, and sigma level analysis

### 4. Monitor Dashboard
- **Dashboard** provides real-time overview
- View recent activity and key metrics
- Monitor alert status

## Data Format Requirements

### CSV File Format
```csv
timestamp,product_line,measurement_type,value,unit,operator_id,batch_id,equipment_id,specification_lower,specification_upper,target_value
2024-01-15 08:00:00,Line_A,Diameter,10.02,mm,OP001,B001,EQ001,9.95,10.05,10.00
```

### Required Columns
- **timestamp**: Date and time (YYYY-MM-DD HH:MM:SS)
- **product_line**: Production line identifier
- **measurement_type**: Type of measurement (e.g., Diameter, Length)
- **value**: Measured value (numeric)
- **unit**: Unit of measurement (optional)
- **specification_lower**: Lower specification limit (optional)
- **specification_upper**: Upper specification limit (optional)
- **target_value**: Target/nominal value (optional)

## System Architecture

```
qc_monitor/
├── main.py                 # Streamlit web application
├── config/                 # Configuration management
│   ├── settings.py         # Settings and configuration
│   └── constants.py        # SPC constants and formulas
├── data/                   # Data handling modules
│   ├── storage.py          # Database operations
│   ├── ingestion.py        # Data import and processing
│   └── validation.py       # Data quality validation
├── analysis/               # Statistical analysis
│   ├── spc.py             # Statistical Process Control
│   ├── capability.py       # Process capability analysis
│   └── western_electric.py # Western Electric Rules
├── visualization/          # Charts and graphs
│   └── charts.py          # Interactive chart generation
└── sample_data/           # Sample datasets
    └── sample_measurements.csv
```

## Key Components

### Statistical Process Control Engine
- Implements industry-standard SPC calculations
- Supports multiple chart types with automatic limit calculation
- Real-time violation detection using Western Electric Rules

### Process Capability Analyzer
- Comprehensive capability index calculations
- Statistical interpretation and recommendations
- Visual capability analysis with distribution charts

### Interactive Dashboard
- Real-time monitoring interface
- Multi-tab navigation for different functions
- Responsive design for various screen sizes

### Data Validation System
- Automated data quality checks
- Missing value detection and handling
- Outlier identification and reporting

## Configuration

The system uses a JSON configuration file (`qc_config.json`) for customization:

```json
{
  "default_chart_type": "xbar_r",
  "sample_size": 5,
  "confidence_level": 0.9973,
  "rules_to_apply": [1, 2, 3, 4],
  "minimum_samples": 25,
  "data_retention_days": 365
}
```

## Advanced Features

### Western Electric Rules Implementation
Complete implementation of all 8 Western Electric Rules:
1. One point beyond 3σ limits
2. Two out of three consecutive points beyond 2σ limits
3. Four out of five consecutive points beyond 1σ limits
4. Eight consecutive points on one side of center line
5. Six consecutive points increasing or decreasing
6. Fourteen consecutive points alternating up and down
7. Fifteen consecutive points within 1σ limits
8. Eight consecutive points beyond 1σ limits on both sides

### Control Chart Types
- **X-bar & R Charts**: For variable data with subgroups
- **X-bar & S Charts**: For larger subgroup sizes (n > 10)
- **Individual & Moving Range**: For individual measurements
- **p-Charts**: For fraction defective (attribute data)
- **c-Charts**: For count of defects

### Process Capability Indices
- **Cp**: Process capability (potential)
- **Cpk**: Process capability (actual)
- **Pp**: Process performance (overall)
- **Ppk**: Process performance (actual)
- **Cpm**: Taguchi capability index

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure all required packages are installed
   - Check Python version (3.8+ required)

2. **Data Import Issues**
   - Verify CSV format matches requirements
   - Check timestamp format (ISO 8601)
   - Ensure numeric columns contain valid numbers

3. **Chart Generation Problems**
   - Verify sufficient data points for analysis
   - Check that data contains required columns
   - Ensure sample size is appropriate for chart type

### Performance Optimization
- Use appropriate sample sizes for your data volume
- Regular database cleanup for better performance
- Consider data aggregation for large datasets

## Contributing

To contribute to this project:
1. Follow the existing code structure and naming conventions
2. Include appropriate error handling and logging
3. Add unit tests for new functionality
4. Update documentation for any new features

## License

This project is designed for educational and industrial use in quality control applications.

## Support

For questions, issues, or feature requests:
- Review the troubleshooting section
- Check the configuration options
- Examine log files for error details