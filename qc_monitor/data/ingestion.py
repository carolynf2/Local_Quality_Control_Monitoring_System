"""
Data ingestion module for Quality Control Monitoring System
Handles importing data from various file formats (CSV, Excel, JSON)
"""

import pandas as pd
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import numpy as np

class DataIngestion:
    def __init__(self):
        """Initialize data ingestion module"""
        self.logger = logging.getLogger(__name__)
        self.supported_formats = ['.csv', '.xlsx', '.xls', '.json']

    def load_csv(self, file_path: Union[str, Path], **kwargs) -> pd.DataFrame:
        """Load data from CSV file"""
        try:
            # Default CSV parameters
            default_params = {
                'encoding': 'utf-8',
                'parse_dates': ['timestamp'],
                'date_parser': pd.to_datetime
            }
            default_params.update(kwargs)

            df = pd.read_csv(file_path, **default_params)
            self.logger.info(f"Successfully loaded CSV file: {file_path}")
            return df

        except Exception as e:
            self.logger.error(f"Error loading CSV file {file_path}: {e}")
            raise

    def load_excel(self, file_path: Union[str, Path], sheet_name: str = 0, **kwargs) -> pd.DataFrame:
        """Load data from Excel file"""
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)

            # Convert timestamp column if it exists
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])

            self.logger.info(f"Successfully loaded Excel file: {file_path}, sheet: {sheet_name}")
            return df

        except Exception as e:
            self.logger.error(f"Error loading Excel file {file_path}: {e}")
            raise

    def load_json(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Load configuration or metadata from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.logger.info(f"Successfully loaded JSON file: {file_path}")
            return data

        except Exception as e:
            self.logger.error(f"Error loading JSON file {file_path}: {e}")
            raise

    def auto_detect_format(self, file_path: Union[str, Path]) -> str:
        """Auto-detect file format based on extension"""
        path = Path(file_path)
        extension = path.suffix.lower()

        if extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {extension}")

        return extension

    def load_file(self, file_path: Union[str, Path], **kwargs) -> Union[pd.DataFrame, Dict]:
        """Load file automatically based on extension"""
        try:
            file_format = self.auto_detect_format(file_path)

            if file_format == '.csv':
                return self.load_csv(file_path, **kwargs)
            elif file_format in ['.xlsx', '.xls']:
                return self.load_excel(file_path, **kwargs)
            elif file_format == '.json':
                return self.load_json(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_format}")

        except Exception as e:
            self.logger.error(f"Error loading file {file_path}: {e}")
            raise

    def batch_load_directory(self, directory_path: Union[str, Path],
                           file_pattern: str = "*.csv") -> List[pd.DataFrame]:
        """Load multiple files from a directory"""
        try:
            directory = Path(directory_path)
            if not directory.exists():
                raise FileNotFoundError(f"Directory not found: {directory_path}")

            files = list(directory.glob(file_pattern))
            if not files:
                self.logger.warning(f"No files found matching pattern: {file_pattern}")
                return []

            dataframes = []
            for file_path in files:
                try:
                    df = self.load_file(file_path)
                    if isinstance(df, pd.DataFrame):
                        # Add source file column
                        df['source_file'] = str(file_path.name)
                        dataframes.append(df)
                except Exception as e:
                    self.logger.error(f"Error loading file {file_path}: {e}")
                    continue

            self.logger.info(f"Successfully loaded {len(dataframes)} files from {directory_path}")
            return dataframes

        except Exception as e:
            self.logger.error(f"Error batch loading from directory {directory_path}: {e}")
            raise

    def combine_dataframes(self, dataframes: List[pd.DataFrame]) -> pd.DataFrame:
        """Combine multiple DataFrames into one"""
        try:
            if not dataframes:
                return pd.DataFrame()

            combined_df = pd.concat(dataframes, ignore_index=True)

            # Sort by timestamp if available
            if 'timestamp' in combined_df.columns:
                combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)

            self.logger.info(f"Combined {len(dataframes)} DataFrames into one with {len(combined_df)} rows")
            return combined_df

        except Exception as e:
            self.logger.error(f"Error combining DataFrames: {e}")
            raise

    def standardize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names to match database schema"""
        try:
            # Define column mapping for common variations
            column_mapping = {
                'time': 'timestamp',
                'datetime': 'timestamp',
                'date': 'timestamp',
                'product': 'product_line',
                'line': 'product_line',
                'measurement': 'measurement_type',
                'type': 'measurement_type',
                'measure': 'value',
                'measurement_value': 'value',
                'reading': 'value',
                'units': 'unit',
                'operator': 'operator_id',
                'batch': 'batch_id',
                'equipment': 'equipment_id',
                'machine': 'equipment_id',
                'lower_spec': 'specification_lower',
                'upper_spec': 'specification_upper',
                'spec_lower': 'specification_lower',
                'spec_upper': 'specification_upper',
                'target': 'target_value',
                'nominal': 'target_value'
            }

            # Convert column names to lowercase for matching
            df_copy = df.copy()
            df_copy.columns = df_copy.columns.str.lower().str.strip()

            # Rename columns based on mapping
            df_copy = df_copy.rename(columns=column_mapping)

            self.logger.info("Standardized column names")
            return df_copy

        except Exception as e:
            self.logger.error(f"Error standardizing column names: {e}")
            raise

    def add_missing_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add missing columns with default values"""
        try:
            required_columns = {
                'timestamp': None,
                'product_line': 'Unknown',
                'measurement_type': 'Unknown',
                'value': None,
                'unit': '',
                'operator_id': '',
                'batch_id': '',
                'equipment_id': '',
                'specification_lower': None,
                'specification_upper': None,
                'target_value': None
            }

            df_copy = df.copy()

            for column, default_value in required_columns.items():
                if column not in df_copy.columns:
                    df_copy[column] = default_value
                    self.logger.info(f"Added missing column: {column}")

            return df_copy

        except Exception as e:
            self.logger.error(f"Error adding missing columns: {e}")
            raise

    def process_raw_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process raw data through standardization pipeline"""
        try:
            # Standardize column names
            processed_df = self.standardize_column_names(df)

            # Add missing columns
            processed_df = self.add_missing_columns(processed_df)

            # Ensure timestamp is datetime
            if 'timestamp' in processed_df.columns:
                processed_df['timestamp'] = pd.to_datetime(processed_df['timestamp'])

            # Convert numeric columns
            numeric_columns = ['value', 'specification_lower', 'specification_upper', 'target_value']
            for col in numeric_columns:
                if col in processed_df.columns:
                    processed_df[col] = pd.to_numeric(processed_df[col], errors='coerce')

            self.logger.info(f"Processed raw data: {len(processed_df)} rows")
            return processed_df

        except Exception as e:
            self.logger.error(f"Error processing raw data: {e}")
            raise

    def generate_sample_data(self, num_records: int = 1000,
                           product_lines: List[str] = None,
                           measurement_types: List[str] = None) -> pd.DataFrame:
        """Generate sample measurement data for testing"""
        try:
            if product_lines is None:
                product_lines = ['Line_A', 'Line_B', 'Line_C']

            if measurement_types is None:
                measurement_types = ['Diameter', 'Length', 'Weight', 'Temperature']

            # Generate timestamps
            start_date = datetime.now() - pd.Timedelta(days=30)
            timestamps = pd.date_range(start=start_date, periods=num_records, freq='15min')

            # Generate random data
            np.random.seed(42)  # For reproducible results

            data = []
            for i in range(num_records):
                product_line = np.random.choice(product_lines)
                measurement_type = np.random.choice(measurement_types)

                # Generate realistic measurement values based on type
                if measurement_type == 'Diameter':
                    target = 10.0
                    value = np.random.normal(target, 0.02)
                    spec_lower, spec_upper = 9.95, 10.05
                    unit = 'mm'
                elif measurement_type == 'Length':
                    target = 50.0
                    value = np.random.normal(target, 0.1)
                    spec_lower, spec_upper = 49.8, 50.2
                    unit = 'mm'
                elif measurement_type == 'Weight':
                    target = 100.0
                    value = np.random.normal(target, 1.0)
                    spec_lower, spec_upper = 98.0, 102.0
                    unit = 'g'
                else:  # Temperature
                    target = 25.0
                    value = np.random.normal(target, 0.5)
                    spec_lower, spec_upper = 23.0, 27.0
                    unit = 'C'

                data.append({
                    'timestamp': timestamps[i],
                    'product_line': product_line,
                    'measurement_type': measurement_type,
                    'value': round(value, 3),
                    'unit': unit,
                    'operator_id': f'OP{np.random.randint(1, 6):03d}',
                    'batch_id': f'B{np.random.randint(1, 100):03d}',
                    'equipment_id': f'EQ{np.random.randint(1, 10):03d}',
                    'specification_lower': spec_lower,
                    'specification_upper': spec_upper,
                    'target_value': target
                })

            df = pd.DataFrame(data)
            self.logger.info(f"Generated {num_records} sample records")
            return df

        except Exception as e:
            self.logger.error(f"Error generating sample data: {e}")
            raise