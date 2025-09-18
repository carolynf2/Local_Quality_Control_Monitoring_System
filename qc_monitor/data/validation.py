"""
Data validation module for Quality Control Monitoring System
Performs data quality checks and validation
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime, timedelta

class DataValidator:
    def __init__(self):
        """Initialize data validator"""
        self.logger = logging.getLogger(__name__)
        self.validation_results = {}

    def validate_required_columns(self, df: pd.DataFrame,
                                required_columns: List[str] = None) -> Dict[str, Any]:
        """Validate that required columns are present"""
        if required_columns is None:
            required_columns = ['timestamp', 'product_line', 'measurement_type', 'value']

        missing_columns = [col for col in required_columns if col not in df.columns]

        result = {
            'test': 'required_columns',
            'passed': len(missing_columns) == 0,
            'missing_columns': missing_columns,
            'message': f"Missing columns: {missing_columns}" if missing_columns else "All required columns present"
        }

        self.logger.info(f"Required columns validation: {'PASSED' if result['passed'] else 'FAILED'}")
        return result

    def validate_data_types(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate data types of columns"""
        type_issues = []

        # Check timestamp column
        if 'timestamp' in df.columns:
            if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
                try:
                    pd.to_datetime(df['timestamp'])
                except:
                    type_issues.append("timestamp column cannot be converted to datetime")

        # Check numeric columns
        numeric_columns = ['value', 'specification_lower', 'specification_upper', 'target_value']
        for col in numeric_columns:
            if col in df.columns:
                if not pd.api.types.is_numeric_dtype(df[col]):
                    non_numeric_count = pd.to_numeric(df[col], errors='coerce').isna().sum() - df[col].isna().sum()
                    if non_numeric_count > 0:
                        type_issues.append(f"{col} has {non_numeric_count} non-numeric values")

        result = {
            'test': 'data_types',
            'passed': len(type_issues) == 0,
            'issues': type_issues,
            'message': f"Data type issues: {type_issues}" if type_issues else "All data types valid"
        }

        self.logger.info(f"Data types validation: {'PASSED' if result['passed'] else 'FAILED'}")
        return result

    def validate_missing_values(self, df: pd.DataFrame,
                              critical_columns: List[str] = None) -> Dict[str, Any]:
        """Validate missing values in critical columns"""
        if critical_columns is None:
            critical_columns = ['timestamp', 'product_line', 'measurement_type', 'value']

        missing_info = {}
        critical_missing = False

        for col in df.columns:
            missing_count = df[col].isna().sum()
            missing_percentage = (missing_count / len(df)) * 100

            missing_info[col] = {
                'count': int(missing_count),
                'percentage': round(missing_percentage, 2)
            }

            if col in critical_columns and missing_count > 0:
                critical_missing = True

        result = {
            'test': 'missing_values',
            'passed': not critical_missing,
            'missing_info': missing_info,
            'message': "Critical columns have missing values" if critical_missing else "No missing values in critical columns"
        }

        self.logger.info(f"Missing values validation: {'PASSED' if result['passed'] else 'FAILED'}")
        return result

    def validate_value_ranges(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate that measurement values are within reasonable ranges"""
        range_issues = []

        if 'value' in df.columns:
            # Check for negative values where they shouldn't exist
            negative_count = (df['value'] < 0).sum()
            if negative_count > 0:
                range_issues.append(f"{negative_count} negative measurement values found")

            # Check for extremely large values (potential data entry errors)
            value_std = df['value'].std()
            value_mean = df['value'].mean()
            extreme_threshold = value_mean + 5 * value_std
            extreme_count = (df['value'] > extreme_threshold).sum()
            if extreme_count > 0:
                range_issues.append(f"{extreme_count} extremely large values found (>{extreme_threshold:.2f})")

            # Check specification limits consistency
            if all(col in df.columns for col in ['specification_lower', 'specification_upper']):
                invalid_specs = df['specification_lower'] >= df['specification_upper']
                invalid_spec_count = invalid_specs.sum()
                if invalid_spec_count > 0:
                    range_issues.append(f"{invalid_spec_count} records with invalid specification limits")

        result = {
            'test': 'value_ranges',
            'passed': len(range_issues) == 0,
            'issues': range_issues,
            'message': f"Value range issues: {range_issues}" if range_issues else "All values within expected ranges"
        }

        self.logger.info(f"Value ranges validation: {'PASSED' if result['passed'] else 'FAILED'}")
        return result

    def validate_timestamp_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate timestamp consistency and ordering"""
        timestamp_issues = []

        if 'timestamp' in df.columns:
            # Check for duplicate timestamps
            duplicate_count = df['timestamp'].duplicated().sum()
            if duplicate_count > 0:
                timestamp_issues.append(f"{duplicate_count} duplicate timestamps found")

            # Check for future timestamps
            future_count = (df['timestamp'] > datetime.now()).sum()
            if future_count > 0:
                timestamp_issues.append(f"{future_count} future timestamps found")

            # Check for very old timestamps (more than 10 years)
            old_threshold = datetime.now() - timedelta(days=365*10)
            old_count = (df['timestamp'] < old_threshold).sum()
            if old_count > 0:
                timestamp_issues.append(f"{old_count} very old timestamps found (>10 years)")

            # Check for reasonable timestamp gaps
            if len(df) > 1:
                df_sorted = df.sort_values('timestamp')
                time_diffs = df_sorted['timestamp'].diff().dropna()
                max_gap = time_diffs.max()
                if max_gap > timedelta(days=30):
                    timestamp_issues.append(f"Large time gap detected: {max_gap}")

        result = {
            'test': 'timestamp_consistency',
            'passed': len(timestamp_issues) == 0,
            'issues': timestamp_issues,
            'message': f"Timestamp issues: {timestamp_issues}" if timestamp_issues else "Timestamps are consistent"
        }

        self.logger.info(f"Timestamp consistency validation: {'PASSED' if result['passed'] else 'FAILED'}")
        return result

    def validate_categorical_values(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate categorical columns for consistency"""
        categorical_issues = []
        categorical_info = {}

        categorical_columns = ['product_line', 'measurement_type', 'unit', 'operator_id', 'equipment_id']

        for col in categorical_columns:
            if col in df.columns:
                unique_values = df[col].dropna().unique()
                categorical_info[col] = {
                    'unique_count': len(unique_values),
                    'values': list(unique_values)[:10]  # First 10 values
                }

                # Check for inconsistent naming (case variations)
                if len(unique_values) > 1:
                    lower_values = [str(v).lower() for v in unique_values if pd.notna(v)]
                    if len(set(lower_values)) < len(unique_values):
                        categorical_issues.append(f"{col} has case-inconsistent values")

                # Check for excessive unique values (potential data quality issue)
                if col in ['operator_id', 'equipment_id'] and len(unique_values) > 100:
                    categorical_issues.append(f"{col} has unusually many unique values ({len(unique_values)})")

        result = {
            'test': 'categorical_values',
            'passed': len(categorical_issues) == 0,
            'issues': categorical_issues,
            'categorical_info': categorical_info,
            'message': f"Categorical issues: {categorical_issues}" if categorical_issues else "Categorical values are consistent"
        }

        self.logger.info(f"Categorical values validation: {'PASSED' if result['passed'] else 'FAILED'}")
        return result

    def detect_outliers(self, df: pd.DataFrame, method: str = 'iqr') -> Dict[str, Any]:
        """Detect outliers in measurement values"""
        outlier_info = {}

        if 'value' in df.columns:
            values = df['value'].dropna()

            if method == 'iqr':
                Q1 = values.quantile(0.25)
                Q3 = values.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outliers = (values < lower_bound) | (values > upper_bound)
                outlier_count = outliers.sum()

            elif method == 'zscore':
                z_scores = np.abs((values - values.mean()) / values.std())
                outliers = z_scores > 3
                outlier_count = outliers.sum()

            else:
                raise ValueError(f"Unknown outlier detection method: {method}")

            outlier_percentage = (outlier_count / len(values)) * 100

            outlier_info = {
                'method': method,
                'count': int(outlier_count),
                'percentage': round(outlier_percentage, 2),
                'total_values': len(values)
            }

        result = {
            'test': 'outlier_detection',
            'passed': True,  # This is informational, not a pass/fail test
            'outlier_info': outlier_info,
            'message': f"Found {outlier_info.get('count', 0)} outliers ({outlier_info.get('percentage', 0)}%)"
        }

        self.logger.info(f"Outlier detection: Found {outlier_info.get('count', 0)} outliers")
        return result

    def run_full_validation(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Run complete validation suite"""
        validation_results = {
            'timestamp': datetime.now(),
            'total_records': len(df),
            'tests': []
        }

        # Run all validation tests
        tests = [
            self.validate_required_columns(df),
            self.validate_data_types(df),
            self.validate_missing_values(df),
            self.validate_value_ranges(df),
            self.validate_timestamp_consistency(df),
            self.validate_categorical_values(df),
            self.detect_outliers(df)
        ]

        validation_results['tests'] = tests

        # Calculate overall pass rate
        passed_tests = sum(1 for test in tests if test['passed'])
        total_tests = len([test for test in tests if test['test'] != 'outlier_detection'])  # Exclude informational test
        validation_results['pass_rate'] = (passed_tests / total_tests) * 100 if total_tests > 0 else 0

        # Determine overall status
        validation_results['overall_status'] = 'PASSED' if validation_results['pass_rate'] == 100 else 'FAILED'

        self.validation_results = validation_results
        self.logger.info(f"Full validation completed: {validation_results['overall_status']} "
                        f"({validation_results['pass_rate']:.1f}% pass rate)")

        return validation_results

    def generate_validation_report(self, validation_results: Dict[str, Any] = None) -> str:
        """Generate a human-readable validation report"""
        if validation_results is None:
            validation_results = self.validation_results

        if not validation_results:
            return "No validation results available"

        report = []
        report.append("=" * 60)
        report.append("DATA VALIDATION REPORT")
        report.append("=" * 60)
        report.append(f"Timestamp: {validation_results['timestamp']}")
        report.append(f"Total Records: {validation_results['total_records']:,}")
        report.append(f"Overall Status: {validation_results['overall_status']}")
        report.append(f"Pass Rate: {validation_results['pass_rate']:.1f}%")
        report.append("")

        for test in validation_results['tests']:
            report.append(f"Test: {test['test'].replace('_', ' ').title()}")
            report.append(f"Status: {'PASSED' if test['passed'] else 'FAILED'}")
            report.append(f"Message: {test['message']}")
            report.append("-" * 40)

        return "\n".join(report)

    def clean_data(self, df: pd.DataFrame, validation_results: Dict[str, Any] = None) -> pd.DataFrame:
        """Clean data based on validation results"""
        if validation_results is None:
            validation_results = self.validation_results

        cleaned_df = df.copy()

        # Remove records with missing critical values
        critical_columns = ['timestamp', 'product_line', 'measurement_type', 'value']
        for col in critical_columns:
            if col in cleaned_df.columns:
                before_count = len(cleaned_df)
                cleaned_df = cleaned_df.dropna(subset=[col])
                after_count = len(cleaned_df)
                if before_count != after_count:
                    self.logger.info(f"Removed {before_count - after_count} records with missing {col}")

        # Convert data types
        if 'timestamp' in cleaned_df.columns:
            cleaned_df['timestamp'] = pd.to_datetime(cleaned_df['timestamp'], errors='coerce')

        numeric_columns = ['value', 'specification_lower', 'specification_upper', 'target_value']
        for col in numeric_columns:
            if col in cleaned_df.columns:
                cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='coerce')

        # Remove duplicates based on timestamp and key fields
        if all(col in cleaned_df.columns for col in ['timestamp', 'product_line', 'measurement_type']):
            before_count = len(cleaned_df)
            cleaned_df = cleaned_df.drop_duplicates(subset=['timestamp', 'product_line', 'measurement_type'])
            after_count = len(cleaned_df)
            if before_count != after_count:
                self.logger.info(f"Removed {before_count - after_count} duplicate records")

        # Sort by timestamp
        if 'timestamp' in cleaned_df.columns:
            cleaned_df = cleaned_df.sort_values('timestamp').reset_index(drop=True)

        self.logger.info(f"Data cleaning completed: {len(df)} -> {len(cleaned_df)} records")
        return cleaned_df