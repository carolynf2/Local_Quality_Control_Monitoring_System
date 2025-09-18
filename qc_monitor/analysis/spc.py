"""
Statistical Process Control (SPC) module
Implements various control charts and SPC calculations
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Tuple, Optional
from scipy import stats
import math

from ..config.constants import (
    XBAR_R_CONSTANTS, XBAR_S_CONSTANTS, IMR_CONSTANTS,
    get_control_constants, get_sigma_multiplier
)

class SPCCalculator:
    def __init__(self, confidence_level: float = 0.9973):
        """Initialize SPC calculator with confidence level"""
        self.confidence_level = confidence_level
        self.sigma_multiplier = get_sigma_multiplier(confidence_level)
        self.logger = logging.getLogger(__name__)

    def calculate_xbar_r_limits(self, data: pd.DataFrame, sample_size: int = 5) -> Dict[str, float]:
        """Calculate control limits for X-bar and R charts"""
        try:
            if len(data) < sample_size:
                raise ValueError(f"Insufficient data: need at least {sample_size} points")

            # Get constants
            constants = get_control_constants('xbar_r', sample_size)
            if not constants:
                raise ValueError(f"No constants available for sample size {sample_size}")

            # Group data into subgroups
            subgroups = self._create_subgroups(data, sample_size)

            # Calculate subgroup means and ranges
            subgroup_means = [np.mean(group) for group in subgroups]
            subgroup_ranges = [np.max(group) - np.min(group) for group in subgroups]

            # Calculate center lines
            xbar_center = np.mean(subgroup_means)
            r_center = np.mean(subgroup_ranges)

            # Calculate control limits for X-bar chart
            xbar_ucl = xbar_center + constants['A2'] * r_center
            xbar_lcl = xbar_center - constants['A2'] * r_center

            # Calculate control limits for R chart
            r_ucl = constants['D4'] * r_center
            r_lcl = constants['D3'] * r_center

            limits = {
                'xbar_ucl': xbar_ucl,
                'xbar_lcl': xbar_lcl,
                'xbar_center': xbar_center,
                'r_ucl': r_ucl,
                'r_lcl': r_lcl,
                'r_center': r_center,
                'sample_size': sample_size,
                'num_subgroups': len(subgroups)
            }

            self.logger.info(f"Calculated X-bar R limits: UCL={xbar_ucl:.4f}, LCL={xbar_lcl:.4f}")
            return limits

        except Exception as e:
            self.logger.error(f"Error calculating X-bar R limits: {e}")
            raise

    def calculate_xbar_s_limits(self, data: pd.DataFrame, sample_size: int = 5) -> Dict[str, float]:
        """Calculate control limits for X-bar and S charts"""
        try:
            if len(data) < sample_size:
                raise ValueError(f"Insufficient data: need at least {sample_size} points")

            # Get constants
            constants = get_control_constants('xbar_s', sample_size)
            if not constants:
                raise ValueError(f"No constants available for sample size {sample_size}")

            # Group data into subgroups
            subgroups = self._create_subgroups(data, sample_size)

            # Calculate subgroup means and standard deviations
            subgroup_means = [np.mean(group) for group in subgroups]
            subgroup_stds = [np.std(group, ddof=1) for group in subgroups]

            # Calculate center lines
            xbar_center = np.mean(subgroup_means)
            s_center = np.mean(subgroup_stds)

            # Calculate control limits for X-bar chart
            xbar_ucl = xbar_center + constants['A3'] * s_center
            xbar_lcl = xbar_center - constants['A3'] * s_center

            # Calculate control limits for S chart
            s_ucl = constants['B4'] * s_center
            s_lcl = constants['B3'] * s_center

            limits = {
                'xbar_ucl': xbar_ucl,
                'xbar_lcl': xbar_lcl,
                'xbar_center': xbar_center,
                's_ucl': s_ucl,
                's_lcl': s_lcl,
                's_center': s_center,
                'sample_size': sample_size,
                'num_subgroups': len(subgroups)
            }

            self.logger.info(f"Calculated X-bar S limits: UCL={xbar_ucl:.4f}, LCL={xbar_lcl:.4f}")
            return limits

        except Exception as e:
            self.logger.error(f"Error calculating X-bar S limits: {e}")
            raise

    def calculate_individuals_limits(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calculate control limits for Individual and Moving Range charts"""
        try:
            if len(data) < 3:
                raise ValueError("Insufficient data: need at least 3 points for I-MR chart")

            values = data['value'].values

            # Calculate moving ranges
            moving_ranges = [abs(values[i] - values[i-1]) for i in range(1, len(values))]
            mr_center = np.mean(moving_ranges)

            # Calculate individuals chart limits
            individuals_center = np.mean(values)
            individuals_ucl = individuals_center + IMR_CONSTANTS['E2'] * mr_center
            individuals_lcl = individuals_center - IMR_CONSTANTS['E2'] * mr_center

            # Calculate moving range chart limits
            mr_ucl = IMR_CONSTANTS['D4'] * mr_center
            mr_lcl = IMR_CONSTANTS['D3'] * mr_center

            limits = {
                'individuals_ucl': individuals_ucl,
                'individuals_lcl': individuals_lcl,
                'individuals_center': individuals_center,
                'mr_ucl': mr_ucl,
                'mr_lcl': mr_lcl,
                'mr_center': mr_center,
                'num_points': len(values)
            }

            self.logger.info(f"Calculated I-MR limits: UCL={individuals_ucl:.4f}, LCL={individuals_lcl:.4f}")
            return limits

        except Exception as e:
            self.logger.error(f"Error calculating I-MR limits: {e}")
            raise

    def calculate_p_chart_limits(self, data: pd.DataFrame, sample_sizes: List[int] = None) -> Dict[str, Any]:
        """Calculate control limits for p chart (proportion defective)"""
        try:
            if 'defective_count' not in data.columns or 'sample_size' not in data.columns:
                raise ValueError("p chart requires 'defective_count' and 'sample_size' columns")

            defective_counts = data['defective_count'].values
            sample_sizes_array = data['sample_size'].values

            # Calculate proportions
            proportions = defective_counts / sample_sizes_array

            # Calculate center line (average proportion)
            p_center = np.sum(defective_counts) / np.sum(sample_sizes_array)

            # Calculate control limits (variable if sample sizes differ)
            if len(set(sample_sizes_array)) == 1:
                # Constant sample size
                n = sample_sizes_array[0]
                std_error = math.sqrt(p_center * (1 - p_center) / n)
                ucl = p_center + 3 * std_error
                lcl = max(0, p_center - 3 * std_error)

                limits = {
                    'p_center': p_center,
                    'ucl': ucl,
                    'lcl': lcl,
                    'constant_sample_size': True,
                    'sample_size': n
                }
            else:
                # Variable sample sizes
                ucl_values = []
                lcl_values = []

                for n in sample_sizes_array:
                    std_error = math.sqrt(p_center * (1 - p_center) / n)
                    ucl_values.append(p_center + 3 * std_error)
                    lcl_values.append(max(0, p_center - 3 * std_error))

                limits = {
                    'p_center': p_center,
                    'ucl_values': ucl_values,
                    'lcl_values': lcl_values,
                    'constant_sample_size': False,
                    'sample_sizes': sample_sizes_array.tolist()
                }

            self.logger.info(f"Calculated p chart limits: center={p_center:.4f}")
            return limits

        except Exception as e:
            self.logger.error(f"Error calculating p chart limits: {e}")
            raise

    def calculate_c_chart_limits(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calculate control limits for c chart (count of defects)"""
        try:
            if 'defect_count' not in data.columns:
                raise ValueError("c chart requires 'defect_count' column")

            defect_counts = data['defect_count'].values
            c_center = np.mean(defect_counts)

            # Control limits for c chart
            std_error = math.sqrt(c_center)
            ucl = c_center + 3 * std_error
            lcl = max(0, c_center - 3 * std_error)

            limits = {
                'c_center': c_center,
                'ucl': ucl,
                'lcl': lcl,
                'num_samples': len(defect_counts)
            }

            self.logger.info(f"Calculated c chart limits: UCL={ucl:.4f}, LCL={lcl:.4f}")
            return limits

        except Exception as e:
            self.logger.error(f"Error calculating c chart limits: {e}")
            raise

    def _create_subgroups(self, data: pd.DataFrame, sample_size: int) -> List[List[float]]:
        """Create subgroups from data for control chart calculations"""
        values = data['value'].values
        subgroups = []

        for i in range(0, len(values), sample_size):
            subgroup = values[i:i + sample_size]
            if len(subgroup) == sample_size:  # Only include complete subgroups
                subgroups.append(subgroup.tolist())

        return subgroups

    def calculate_process_sigma(self, data: pd.DataFrame,
                              specification_lower: float = None,
                              specification_upper: float = None) -> Dict[str, float]:
        """Calculate process sigma level"""
        try:
            values = data['value'].values
            process_mean = np.mean(values)
            process_std = np.std(values, ddof=1)

            results = {
                'process_mean': process_mean,
                'process_std': process_std
            }

            if specification_lower is not None and specification_upper is not None:
                # Calculate sigma level based on specifications
                z_lower = (process_mean - specification_lower) / process_std
                z_upper = (specification_upper - process_mean) / process_std

                min_z = min(abs(z_lower), abs(z_upper))
                sigma_level = min_z

                # Calculate defect rates
                defect_rate_lower = stats.norm.cdf(-abs(z_lower)) * 1e6  # DPMO
                defect_rate_upper = (1 - stats.norm.cdf(abs(z_upper))) * 1e6  # DPMO
                total_defect_rate = defect_rate_lower + defect_rate_upper

                results.update({
                    'sigma_level': sigma_level,
                    'z_lower': z_lower,
                    'z_upper': z_upper,
                    'defect_rate_dpmo': total_defect_rate,
                    'yield_percentage': (1 - total_defect_rate / 1e6) * 100
                })

            self.logger.info(f"Calculated process sigma: {results.get('sigma_level', 'N/A')}")
            return results

        except Exception as e:
            self.logger.error(f"Error calculating process sigma: {e}")
            raise

    def calculate_control_chart_data(self, data: pd.DataFrame, chart_type: str = 'xbar_r',
                                   sample_size: int = 5) -> Dict[str, Any]:
        """Calculate control chart data for plotting"""
        try:
            if chart_type == 'xbar_r':
                limits = self.calculate_xbar_r_limits(data, sample_size)
                chart_data = self._prepare_xbar_r_data(data, sample_size, limits)
            elif chart_type == 'xbar_s':
                limits = self.calculate_xbar_s_limits(data, sample_size)
                chart_data = self._prepare_xbar_s_data(data, sample_size, limits)
            elif chart_type == 'individuals':
                limits = self.calculate_individuals_limits(data)
                chart_data = self._prepare_individuals_data(data, limits)
            else:
                raise ValueError(f"Unsupported chart type: {chart_type}")

            result = {
                'chart_type': chart_type,
                'limits': limits,
                'chart_data': chart_data,
                'sample_size': sample_size
            }

            return result

        except Exception as e:
            self.logger.error(f"Error calculating control chart data: {e}")
            raise

    def _prepare_xbar_r_data(self, data: pd.DataFrame, sample_size: int, limits: Dict) -> Dict:
        """Prepare data for X-bar and R charts"""
        subgroups = self._create_subgroups(data, sample_size)

        subgroup_numbers = list(range(1, len(subgroups) + 1))
        subgroup_means = [np.mean(group) for group in subgroups]
        subgroup_ranges = [np.max(group) - np.min(group) for group in subgroups]

        return {
            'subgroup_numbers': subgroup_numbers,
            'xbar_values': subgroup_means,
            'r_values': subgroup_ranges,
            'timestamps': data['timestamp'].iloc[::sample_size][:len(subgroups)].tolist()
        }

    def _prepare_xbar_s_data(self, data: pd.DataFrame, sample_size: int, limits: Dict) -> Dict:
        """Prepare data for X-bar and S charts"""
        subgroups = self._create_subgroups(data, sample_size)

        subgroup_numbers = list(range(1, len(subgroups) + 1))
        subgroup_means = [np.mean(group) for group in subgroups]
        subgroup_stds = [np.std(group, ddof=1) for group in subgroups]

        return {
            'subgroup_numbers': subgroup_numbers,
            'xbar_values': subgroup_means,
            's_values': subgroup_stds,
            'timestamps': data['timestamp'].iloc[::sample_size][:len(subgroups)].tolist()
        }

    def _prepare_individuals_data(self, data: pd.DataFrame, limits: Dict) -> Dict:
        """Prepare data for Individual and Moving Range charts"""
        values = data['value'].values
        timestamps = data['timestamp'].tolist()

        # Calculate moving ranges
        moving_ranges = [abs(values[i] - values[i-1]) for i in range(1, len(values))]
        mr_timestamps = timestamps[1:]  # Moving ranges have one less point

        return {
            'individuals_values': values.tolist(),
            'individuals_timestamps': timestamps,
            'mr_values': moving_ranges,
            'mr_timestamps': mr_timestamps
        }

    def detect_out_of_control_points(self, chart_data: Dict, limits: Dict,
                                   chart_type: str = 'xbar_r') -> List[Dict]:
        """Detect out-of-control points in control chart data"""
        violations = []

        try:
            if chart_type in ['xbar_r', 'xbar_s']:
                # Check X-bar chart violations
                xbar_values = chart_data['xbar_values']
                ucl = limits['xbar_ucl']
                lcl = limits['xbar_lcl']
                center = limits['xbar_center']

                for i, value in enumerate(xbar_values):
                    if value > ucl:
                        violations.append({
                            'point_index': i,
                            'chart': 'xbar',
                            'value': value,
                            'limit_type': 'UCL',
                            'limit_value': ucl,
                            'violation_type': 'above_ucl'
                        })
                    elif value < lcl:
                        violations.append({
                            'point_index': i,
                            'chart': 'xbar',
                            'value': value,
                            'limit_type': 'LCL',
                            'limit_value': lcl,
                            'violation_type': 'below_lcl'
                        })

                # Check R or S chart violations
                if chart_type == 'xbar_r':
                    r_values = chart_data['r_values']
                    r_ucl = limits['r_ucl']
                    r_lcl = limits['r_lcl']

                    for i, value in enumerate(r_values):
                        if value > r_ucl:
                            violations.append({
                                'point_index': i,
                                'chart': 'r',
                                'value': value,
                                'limit_type': 'UCL',
                                'limit_value': r_ucl,
                                'violation_type': 'above_ucl'
                            })
                        elif value < r_lcl:
                            violations.append({
                                'point_index': i,
                                'chart': 'r',
                                'value': value,
                                'limit_type': 'LCL',
                                'limit_value': r_lcl,
                                'violation_type': 'below_lcl'
                            })

            elif chart_type == 'individuals':
                # Check individuals chart violations
                individuals_values = chart_data['individuals_values']
                ucl = limits['individuals_ucl']
                lcl = limits['individuals_lcl']

                for i, value in enumerate(individuals_values):
                    if value > ucl:
                        violations.append({
                            'point_index': i,
                            'chart': 'individuals',
                            'value': value,
                            'limit_type': 'UCL',
                            'limit_value': ucl,
                            'violation_type': 'above_ucl'
                        })
                    elif value < lcl:
                        violations.append({
                            'point_index': i,
                            'chart': 'individuals',
                            'value': value,
                            'limit_type': 'LCL',
                            'limit_value': lcl,
                            'violation_type': 'below_lcl'
                        })

                # Check moving range violations
                mr_values = chart_data['mr_values']
                mr_ucl = limits['mr_ucl']

                for i, value in enumerate(mr_values):
                    if value > mr_ucl:
                        violations.append({
                            'point_index': i,
                            'chart': 'moving_range',
                            'value': value,
                            'limit_type': 'UCL',
                            'limit_value': mr_ucl,
                            'violation_type': 'above_ucl'
                        })

            self.logger.info(f"Detected {len(violations)} out-of-control points")
            return violations

        except Exception as e:
            self.logger.error(f"Error detecting out-of-control points: {e}")
            raise