"""
Quality Control Monitoring System - Main Application
A comprehensive SPC system for manufacturing quality control
"""

import streamlit as st
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
import plotly.graph_objects as go
from pathlib import Path
import sys

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from data.storage import QCDatabase
from data.ingestion import DataIngestion
from data.validation import DataValidator
from analysis.spc import SPCCalculator
from analysis.capability import ProcessCapabilityAnalyzer
from analysis.western_electric import WesternElectricRules
from visualization.charts import SPCChartGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Page configuration
st.set_page_config(
    page_title="Quality Control Monitoring System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize components
@st.cache_resource
def initialize_components():
    """Initialize all system components"""
    db = QCDatabase()
    ingestion = DataIngestion()
    validator = DataValidator()
    spc_calc = SPCCalculator()
    capability_analyzer = ProcessCapabilityAnalyzer()
    western_electric = WesternElectricRules()
    chart_generator = SPCChartGenerator()

    return db, ingestion, validator, spc_calc, capability_analyzer, western_electric, chart_generator

def main():
    """Main application function"""

    # Initialize components
    db, ingestion, validator, spc_calc, capability_analyzer, western_electric, chart_generator = initialize_components()

    # Sidebar navigation
    st.sidebar.title("🏭 QC Monitor")
    page = st.sidebar.selectbox(
        "Navigate to:",
        ["Dashboard", "Data Import", "Control Charts", "Process Capability",
         "Data Analysis", "Reports", "System Settings"]
    )

    if page == "Dashboard":
        show_dashboard(db, chart_generator)
    elif page == "Data Import":
        show_data_import(db, ingestion, validator)
    elif page == "Control Charts":
        show_control_charts(db, spc_calc, western_electric, chart_generator)
    elif page == "Process Capability":
        show_process_capability(db, capability_analyzer, chart_generator)
    elif page == "Data Analysis":
        show_data_analysis(db, chart_generator)
    elif page == "Reports":
        show_reports(db)
    elif page == "System Settings":
        show_system_settings(db)

def show_dashboard(db, chart_generator):
    """Display main dashboard"""
    st.title("📊 Quality Control Dashboard")

    # Get database statistics
    try:
        stats = db.get_database_stats()

        # Key metrics row
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Measurements", f"{stats['total_measurements']:,}")

        with col2:
            st.metric("Product Lines", len(stats['product_lines']))

        with col3:
            st.metric("Measurement Types", len(stats['measurement_types']))

        with col4:
            recent_alerts = db.get_recent_alerts(hours=24)
            st.metric("Recent Alerts (24h)", len(recent_alerts))

        # Recent activity
        st.subheader("📈 Recent Activity")

        if stats['total_measurements'] > 0:
            # Get recent measurements
            recent_data = db.get_measurements(limit=100)

            if not recent_data.empty:
                # Quick trend chart
                fig = chart_generator.create_trend_chart(recent_data, "Recent Measurements")
                st.plotly_chart(fig, use_container_width=True)

                # Data summary table
                st.subheader("📋 Recent Measurements Summary")
                summary = recent_data.groupby(['product_line', 'measurement_type']).agg({
                    'value': ['count', 'mean', 'std', 'min', 'max'],
                    'timestamp': 'max'
                }).round(4)

                # Flatten column names
                summary.columns = ['_'.join(col).strip() for col in summary.columns]
                summary = summary.rename(columns={
                    'value_count': 'Count',
                    'value_mean': 'Mean',
                    'value_std': 'Std Dev',
                    'value_min': 'Min',
                    'value_max': 'Max',
                    'timestamp_max': 'Last Updated'
                })

                st.dataframe(summary, use_container_width=True)
            else:
                st.info("No measurement data available. Please import data to get started.")
        else:
            st.info("No data available. Please import measurement data to get started.")

    except Exception as e:
        st.error(f"Error loading dashboard: {e}")

def show_data_import(db, ingestion, validator):
    """Display data import interface"""
    st.title("📤 Data Import")

    tab1, tab2, tab3 = st.tabs(["Import Data", "Generate Sample Data", "Data Validation"])

    with tab1:
        st.subheader("Import Measurement Data")

        # File upload
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['csv', 'xlsx', 'xls'],
            help="Supported formats: CSV, Excel (.xlsx, .xls)"
        )

        if uploaded_file:
            try:
                # Load data
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)

                st.success(f"File loaded successfully! Found {len(df)} rows and {len(df.columns)} columns.")

                # Show preview
                st.subheader("Data Preview")
                st.dataframe(df.head(10))

                # Process data
                if st.button("Process and Import Data"):
                    with st.spinner("Processing data..."):
                        # Process raw data
                        processed_df = ingestion.process_raw_data(df)

                        # Validate data
                        validation_results = validator.run_full_validation(processed_df)

                        # Show validation results
                        if validation_results['overall_status'] == 'PASSED':
                            st.success("✅ Data validation passed!")

                            # Clean data and insert
                            cleaned_df = validator.clean_data(processed_df, validation_results)
                            rows_inserted = db.insert_measurements(cleaned_df)

                            st.success(f"✅ Successfully imported {rows_inserted} measurements!")

                        else:
                            st.warning("⚠️ Data validation issues detected:")

                            for test in validation_results['tests']:
                                if not test['passed']:
                                    st.error(f"❌ {test['test']}: {test['message']}")

                            # Option to import anyway
                            if st.button("Import Despite Issues"):
                                cleaned_df = validator.clean_data(processed_df)
                                rows_inserted = db.insert_measurements(cleaned_df)
                                st.success(f"✅ Imported {rows_inserted} measurements (after cleaning)")

            except Exception as e:
                st.error(f"Error processing file: {e}")

    with tab2:
        st.subheader("Generate Sample Data")
        st.write("Generate sample measurement data for testing and demonstration.")

        col1, col2 = st.columns(2)

        with col1:
            num_records = st.number_input("Number of Records", min_value=100, max_value=10000, value=1000)
            product_lines = st.multiselect(
                "Product Lines",
                ['Line_A', 'Line_B', 'Line_C', 'Line_D'],
                default=['Line_A', 'Line_B']
            )

        with col2:
            measurement_types = st.multiselect(
                "Measurement Types",
                ['Diameter', 'Length', 'Weight', 'Temperature', 'Pressure'],
                default=['Diameter', 'Length', 'Weight']
            )

        if st.button("Generate Sample Data"):
            try:
                with st.spinner("Generating sample data..."):
                    sample_df = ingestion.generate_sample_data(
                        num_records=num_records,
                        product_lines=product_lines,
                        measurement_types=measurement_types
                    )

                    rows_inserted = db.insert_measurements(sample_df)
                    st.success(f"✅ Generated and imported {rows_inserted} sample measurements!")

                    # Show preview
                    st.subheader("Sample Data Preview")
                    st.dataframe(sample_df.head())

            except Exception as e:
                st.error(f"Error generating sample data: {e}")

    with tab3:
        st.subheader("Data Validation Report")

        # Get recent data for validation
        recent_data = db.get_measurements(limit=1000)

        if not recent_data.empty:
            if st.button("Run Validation"):
                validation_results = validator.run_full_validation(recent_data)

                # Display results
                if validation_results['overall_status'] == 'PASSED':
                    st.success(f"✅ Validation Passed ({validation_results['pass_rate']:.1f}%)")
                else:
                    st.error(f"❌ Validation Failed ({validation_results['pass_rate']:.1f}%)")

                # Show detailed results
                for test in validation_results['tests']:
                    if test['passed']:
                        st.success(f"✅ {test['test']}: {test['message']}")
                    else:
                        st.error(f"❌ {test['test']}: {test['message']}")

                # Show full report
                with st.expander("Full Validation Report"):
                    report = validator.generate_validation_report(validation_results)
                    st.text(report)
        else:
            st.info("No data available for validation.")

def show_control_charts(db, spc_calc, western_electric, chart_generator):
    """Display control charts interface"""
    st.title("📈 Control Charts")

    # Get available data
    try:
        stats = db.get_database_stats()

        if stats['total_measurements'] == 0:
            st.warning("No measurement data available. Please import data first.")
            return

        # Filters
        col1, col2, col3 = st.columns(3)

        with col1:
            product_line = st.selectbox("Product Line", ['All'] + stats['product_lines'])

        with col2:
            measurement_type = st.selectbox("Measurement Type", ['All'] + stats['measurement_types'])

        with col3:
            chart_type = st.selectbox("Chart Type", ['xbar_r', 'individuals', 'xbar_s'])

        # Additional parameters
        col1, col2 = st.columns(2)

        with col1:
            sample_size = st.number_input("Sample Size", min_value=2, max_value=25, value=5)

        with col2:
            num_points = st.number_input("Number of Recent Points", min_value=50, max_value=1000, value=200)

        if st.button("Generate Control Chart"):
            with st.spinner("Generating control chart..."):
                try:
                    # Get data
                    filters = {}
                    if product_line != 'All':
                        filters['product_line'] = product_line
                    if measurement_type != 'All':
                        filters['measurement_type'] = measurement_type

                    data = db.get_measurements(limit=num_points, **filters)

                    if data.empty:
                        st.error("No data found for selected filters.")
                        return

                    # Calculate control chart data
                    chart_data = spc_calc.calculate_control_chart_data(data, chart_type, sample_size)

                    # Detect violations
                    violations = western_electric.analyze_control_chart(
                        chart_data['chart_data'],
                        chart_data['limits'],
                        chart_type
                    )

                    # Generate chart
                    if chart_type == 'xbar_r':
                        fig = chart_generator.create_xbar_r_chart(
                            chart_data['chart_data'],
                            chart_data['limits'],
                            violations
                        )
                    elif chart_type == 'individuals':
                        fig = chart_generator.create_individuals_chart(
                            chart_data['chart_data'],
                            chart_data['limits'],
                            violations
                        )

                    st.plotly_chart(fig, use_container_width=True)

                    # Show violations summary
                    if violations:
                        st.subheader("🚨 Control Chart Violations")

                        for chart_name, chart_violations in violations.items():
                            if chart_violations:
                                st.write(f"**{chart_name.title()} Chart Violations:**")

                                for violation in chart_violations:
                                    severity_icon = {
                                        'critical': '🔴',
                                        'warning': '🟡',
                                        'info': '🔵'
                                    }.get(violation.get('severity', 'info'), '⚪')

                                    st.write(f"{severity_icon} Point {violation['point_index'] + 1}: {violation['description']}")

                                st.write("---")
                    else:
                        st.success("✅ No control chart violations detected!")

                    # Save control limits
                    if st.button("Save Control Limits"):
                        db.save_control_limits(
                            product_line if product_line != 'All' else 'All',
                            measurement_type if measurement_type != 'All' else 'All',
                            chart_data['limits'].get('xbar_ucl', chart_data['limits'].get('individuals_ucl', 0)),
                            chart_data['limits'].get('xbar_lcl', chart_data['limits'].get('individuals_lcl', 0)),
                            chart_data['limits'].get('xbar_center', chart_data['limits'].get('individuals_center', 0)),
                            sample_size,
                            chart_type
                        )
                        st.success("✅ Control limits saved to database!")

                except Exception as e:
                    st.error(f"Error generating control chart: {e}")

    except Exception as e:
        st.error(f"Error loading control charts: {e}")

def show_process_capability(db, capability_analyzer, chart_generator):
    """Display process capability analysis"""
    st.title("🎯 Process Capability Analysis")

    try:
        stats = db.get_database_stats()

        if stats['total_measurements'] == 0:
            st.warning("No measurement data available. Please import data first.")
            return

        # Filters
        col1, col2 = st.columns(2)

        with col1:
            product_line = st.selectbox("Product Line", stats['product_lines'])

        with col2:
            measurement_type = st.selectbox("Measurement Type", stats['measurement_types'])

        # Specification limits
        st.subheader("Specification Limits")
        col1, col2, col3 = st.columns(3)

        with col1:
            spec_lower = st.number_input("Lower Specification Limit", value=9.95)

        with col2:
            spec_upper = st.number_input("Upper Specification Limit", value=10.05)

        with col3:
            target_value = st.number_input("Target Value", value=10.0)

        if st.button("Analyze Process Capability"):
            with st.spinner("Analyzing process capability..."):
                try:
                    # Get data
                    data = db.get_measurements(
                        product_line=product_line,
                        measurement_type=measurement_type,
                        limit=1000
                    )

                    if data.empty:
                        st.error("No data found for selected filters.")
                        return

                    # Calculate capability
                    capability_results = capability_analyzer.calculate_basic_capability(
                        data, spec_lower, spec_upper, target_value
                    )

                    # Get interpretations
                    interpretations = capability_analyzer.interpret_capability_indices(capability_results)

                    # Display key metrics
                    st.subheader("📊 Capability Indices")

                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric("Cp", f"{capability_results['cp']:.3f}")
                        st.caption(interpretations['cp'])

                    with col2:
                        st.metric("Cpk", f"{capability_results['cpk']:.3f}")
                        st.caption(interpretations['cpk'])

                    with col3:
                        st.metric("Sigma Level", f"{capability_results['sigma_level']:.2f}")
                        st.caption(interpretations['sigma_level'])

                    with col4:
                        st.metric("Yield", f"{capability_results['yield_percentage']:.2f}%")
                        st.caption(f"DPMO: {capability_results['dpmo_total']:.0f}")

                    # Process distribution chart
                    st.subheader("📈 Process Distribution")
                    fig_hist = chart_generator.create_histogram(data, spec_lower, spec_upper, target_value)
                    st.plotly_chart(fig_hist, use_container_width=True)

                    # Capability chart
                    st.subheader("🎯 Capability Analysis")
                    fig_cap = chart_generator.create_capability_chart(capability_results)
                    st.plotly_chart(fig_cap, use_container_width=True)

                    # Detailed report
                    with st.expander("📋 Detailed Capability Report"):
                        report = capability_analyzer.generate_capability_report(capability_results, interpretations)
                        st.text(report)

                except Exception as e:
                    st.error(f"Error analyzing process capability: {e}")

    except Exception as e:
        st.error(f"Error loading process capability: {e}")

def show_data_analysis(db, chart_generator):
    """Display data analysis tools"""
    st.title("🔍 Data Analysis")

    try:
        stats = db.get_database_stats()

        if stats['total_measurements'] == 0:
            st.warning("No measurement data available. Please import data first.")
            return

        tab1, tab2, tab3 = st.tabs(["Trend Analysis", "Statistical Summary", "Data Export"])

        with tab1:
            st.subheader("📈 Trend Analysis")

            # Filters
            col1, col2 = st.columns(2)

            with col1:
                product_line = st.selectbox("Product Line", ['All'] + stats['product_lines'])

            with col2:
                measurement_type = st.selectbox("Measurement Type", ['All'] + stats['measurement_types'])

            # Date range
            col1, col2 = st.columns(2)

            with col1:
                start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))

            with col2:
                end_date = st.date_input("End Date", datetime.now())

            if st.button("Generate Trend Analysis"):
                try:
                    # Get data
                    filters = {
                        'start_date': datetime.combine(start_date, datetime.min.time()),
                        'end_date': datetime.combine(end_date, datetime.max.time())
                    }

                    if product_line != 'All':
                        filters['product_line'] = product_line
                    if measurement_type != 'All':
                        filters['measurement_type'] = measurement_type

                    data = db.get_measurements(**filters)

                    if not data.empty:
                        fig = chart_generator.create_trend_chart(data, measurement_type)
                        st.plotly_chart(fig, use_container_width=True)

                        # Statistical summary
                        st.subheader("📊 Statistical Summary")
                        summary = data['value'].describe()
                        st.dataframe(summary.to_frame().T)
                    else:
                        st.warning("No data found for selected criteria.")

                except Exception as e:
                    st.error(f"Error generating trend analysis: {e}")

        with tab2:
            st.subheader("📊 Statistical Summary")

            data = db.get_measurements(limit=1000)

            if not data.empty:
                # Overall statistics
                st.write("**Overall Statistics:**")
                st.dataframe(data.describe())

                # By product line
                if 'product_line' in data.columns:
                    st.write("**By Product Line:**")
                    by_line = data.groupby('product_line')['value'].describe()
                    st.dataframe(by_line)

                # By measurement type
                if 'measurement_type' in data.columns:
                    st.write("**By Measurement Type:**")
                    by_type = data.groupby('measurement_type')['value'].describe()
                    st.dataframe(by_type)

        with tab3:
            st.subheader("📤 Data Export")

            export_format = st.selectbox("Export Format", ['CSV', 'Excel'])

            if st.button("Export Recent Data"):
                try:
                    data = db.get_measurements(limit=1000)

                    if not data.empty:
                        if export_format == 'CSV':
                            csv = data.to_csv(index=False)
                            st.download_button(
                                label="Download CSV",
                                data=csv,
                                file_name=f"qc_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                        else:
                            # For Excel, we'd need to use BytesIO
                            st.info("Excel export functionality can be implemented with openpyxl")
                    else:
                        st.warning("No data available for export.")

                except Exception as e:
                    st.error(f"Error exporting data: {e}")

    except Exception as e:
        st.error(f"Error loading data analysis: {e}")

def show_reports(db):
    """Display reports interface"""
    st.title("📋 Reports")

    st.subheader("📊 System Reports")

    try:
        stats = db.get_database_stats()

        # Database statistics
        st.write("**Database Statistics:**")
        st.json(stats)

        # Recent alerts
        st.subheader("🚨 Recent Alerts")
        recent_alerts = db.get_recent_alerts(hours=168)  # Last week

        if not recent_alerts.empty:
            st.dataframe(recent_alerts)
        else:
            st.info("No recent alerts.")

    except Exception as e:
        st.error(f"Error loading reports: {e}")

def show_system_settings(db):
    """Display system settings"""
    st.title("⚙️ System Settings")

    st.subheader("🗄️ Database Management")

    try:
        stats = db.get_database_stats()

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Current Database Statistics:**")
            st.json(stats)

        with col2:
            st.write("**Maintenance Actions:**")

            if st.button("Clean Old Data (>1 year)"):
                result = db.cleanup_old_data(days_to_keep=365)
                st.success(f"Cleanup completed: {result}")

            if st.button("Get Database Info"):
                st.info(f"Database path: {db.db_path}")

    except Exception as e:
        st.error(f"Error loading system settings: {e}")

if __name__ == "__main__":
    main()