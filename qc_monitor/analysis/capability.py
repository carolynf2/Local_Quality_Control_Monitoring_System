"""
Process Capability Analysis module
Calculates Cp, Cpk, Pp, Ppk and other capability indices
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Tuple, Optional
from scipy import stats
import math

class ProcessCapabilityAnalyzer:
    def __init__(self):
        """Initialize Process Capability Analyzer"""
        self.logger = logging.getLogger(__name__)

    def calculate_basic_capability(self, data: pd.DataFrame,
                                 specification_lower: float,
                                 specification_upper: float,
                                 target_value: Optional[float] = None) -> Dict[str, float]:
        """Calculate basic process capability indices (Cp, Cpk, Pp, Ppk)"""
        try:
            values = data['value'].dropna().values

            if len(values) < 30:
                self.logger.warning(f"Small sample size ({len(values)}). Results may not be reliable.")

            # Basic statistics
            process_mean = np.mean(values)
            process_std = np.std(values, ddof=1)  # Sample standard deviation
            process_range = specification_upper - specification_lower

            if target_value is None:
                target_value = (specification_upper + specification_lower) / 2

            # Calculate Cp (Process Capability)
            cp = process_range / (6 * process_std) if process_std > 0 else float('inf')

            # Calculate Cpk (Process Capability accounting for centering)
            cpu = (specification_upper - process_mean) / (3 * process_std) if process_std > 0 else float('inf')
            cpl = (process_mean - specification_lower) / (3 * process_std) if process_std > 0 else float('inf')
            cpk = min(cpu, cpl)

            # Calculate Pp (Process Performance - uses overall variation)
            # For simplicity, using same as Cp unless historical data is available
            pp = cp

            # Calculate Ppk (Process Performance accounting for centering)
            ppu = (specification_upper - process_mean) / (3 * process_std) if process_std > 0 else float('inf')
            ppl = (process_mean - specification_lower) / (3 * process_std) if process_std > 0 else float('inf')
            ppk = min(ppu, ppl)

            # Calculate Cpm (Taguchi capability index)
            tau_squared = (process_mean - target_value) ** 2
            sigma_squared = process_std ** 2
            cpm = process_range / (6 * math.sqrt(sigma_squared + tau_squared)) if (sigma_squared + tau_squared) > 0 else float('inf')

            # Calculate process sigma level
            z_min = min(abs((process_mean - specification_lower) / process_std),
                       abs((specification_upper - process_mean) / process_std))
            sigma_level = z_min

            # Calculate defect rates (DPMO - Defects Per Million Opportunities)
            z_lower = (process_mean - specification_lower) / process_std
            z_upper = (specification_upper - process_mean) / process_std

            dpmo_lower = stats.norm.cdf(-abs(z_lower)) * 1e6
            dpmo_upper = (1 - stats.norm.cdf(abs(z_upper))) * 1e6
            total_dpmo = dpmo_lower + dpmo_upper

            yield_percentage = (1 - total_dpmo / 1e6) * 100

            results = {
                'sample_size': len(values),
                'process_mean': process_mean,
                'process_std': process_std,
                'specification_lower': specification_lower,
                'specification_upper': specification_upper,
                'target_value': target_value,
                'cp': cp,
                'cpk': cpk,
                'cpu': cpu,
                'cpl': cpl,
                'pp': pp,
                'ppk': ppk,
                'ppu': ppu,
                'ppl': ppl,
                'cpm': cpm,
                'sigma_level': sigma_level,
                'z_lower': z_lower,
                'z_upper': z_upper,
                'dpmo_total': total_dpmo,
                'dpmo_lower': dpmo_lower,
                'dpmo_upper': dpmo_upper,
                'yield_percentage': yield_percentage
            }

            self.logger.info(f"Calculated capability indices: Cp={cp:.3f}, Cpk={cpk:.3f}")
            return results

        except Exception as e:
            self.logger.error(f"Error calculating capability indices: {e}")
            raise

    def interpret_capability_indices(self, capability_results: Dict[str, float]) -> Dict[str, str]:
        """Interpret capability indices and provide recommendations"""
        try:
            cp = capability_results.get('cp', 0)
            cpk = capability_results.get('cpk', 0)
            sigma_level = capability_results.get('sigma_level', 0)

            interpretations = {}

            # Interpret Cp
            if cp >= 2.0:
                interpretations['cp'] = "Excellent - Process variation is very small"
            elif cp >= 1.33:
                interpretations['cp'] = "Good - Process is capable"
            elif cp >= 1.0:
                interpretations['cp'] = "Marginal - Process needs improvement"
            else:
                interpretations['cp'] = "Poor - Process is not capable"

            # Interpret Cpk
            if cpk >= 2.0:
                interpretations['cpk'] = "Excellent - Process is well-centered and capable"
            elif cpk >= 1.33:
                interpretations['cpk'] = "Good - Process is capable and reasonably centered"
            elif cpk >= 1.0:
                interpretations['cpk'] = "Marginal - Process meets specifications but needs monitoring"
            else:
                interpretations['cpk'] = "Poor - Process does not meet specifications"

            # Interpret Sigma Level
            if sigma_level >= 6.0:
                interpretations['sigma_level'] = "World Class (6 Sigma)"
            elif sigma_level >= 5.0:
                interpretations['sigma_level'] = "Excellent (5 Sigma)"
            elif sigma_level >= 4.0:
                interpretations['sigma_level'] = "Good (4 Sigma)"
            elif sigma_level >= 3.0:
                interpretations['sigma_level'] = "Average (3 Sigma)"
            else:
                interpretations['sigma_level'] = "Poor (< 3 Sigma)"

            # Overall recommendation
            if cpk >= 1.33 and cp >= 1.33:
                interpretations['overall'] = "Process is capable and well-controlled"
            elif cpk >= 1.0 and cp >= 1.0:
                interpretations['overall'] = "Process meets requirements but has room for improvement"
            else:
                interpretations['overall'] = "Process improvement required - consider reducing variation or adjusting centering"

            return interpretations

        except Exception as e:
            self.logger.error(f"Error interpreting capability indices: {e}")
            raise

    def calculate_capability_by_subgroup(self, data: pd.DataFrame,
                                       specification_lower: float,
                                       specification_upper: float,
                                       subgroup_column: str = 'product_line') -> Dict[str, Dict]:
        """Calculate capability indices for each subgroup"""
        try:
            results = {}

            for subgroup, group_data in data.groupby(subgroup_column):
                if len(group_data) >= 10:  # Minimum sample size for meaningful analysis
                    capability = self.calculate_basic_capability(
                        group_data, specification_lower, specification_upper
                    )
                    results[str(subgroup)] = capability
                else:
                    self.logger.warning(f"Insufficient data for subgroup {subgroup} ({len(group_data)} points)")

            self.logger.info(f"Calculated capability for {len(results)} subgroups")
            return results

        except Exception as e:
            self.logger.error(f"Error calculating capability by subgroup: {e}")
            raise

    def calculate_short_term_capability(self, data: pd.DataFrame,
                                      specification_lower: float,
                                      specification_upper: float,
                                      subgroup_size: int = 5) -> Dict[str, float]:
        """Calculate short-term capability using within-subgroup variation"""
        try:
            # Create subgroups
            values = data['value'].values
            subgroups = []

            for i in range(0, len(values), subgroup_size):
                subgroup = values[i:i + subgroup_size]
                if len(subgroup) == subgroup_size:
                    subgroups.append(subgroup)

            if len(subgroups) < 2:
                raise ValueError("Insufficient subgroups for short-term capability calculation")

            # Calculate within-subgroup standard deviation
            subgroup_stds = [np.std(subgroup, ddof=1) for subgroup in subgroups]
            within_std = np.mean(subgroup_stds)

            # Calculate overall mean
            overall_mean = np.mean(values)

            # Calculate short-term indices
            process_range = specification_upper - specification_lower
            cp_st = process_range / (6 * within_std) if within_std > 0 else float('inf')

            cpu_st = (specification_upper - overall_mean) / (3 * within_std) if within_std > 0 else float('inf')
            cpl_st = (overall_mean - specification_lower) / (3 * within_std) if within_std > 0 else float('inf')
            cpk_st = min(cpu_st, cpl_st)

            results = {
                'cp_st': cp_st,
                'cpk_st': cpk_st,
                'cpu_st': cpu_st,
                'cpl_st': cpl_st,
                'within_std': within_std,
                'overall_mean': overall_mean,
                'num_subgroups': len(subgroups),
                'subgroup_size': subgroup_size
            }

            self.logger.info(f"Calculated short-term capability: Cp(ST)={cp_st:.3f}, Cpk(ST)={cpk_st:.3f}")
            return results

        except Exception as e:
            self.logger.error(f"Error calculating short-term capability: {e}")
            raise

    def calculate_machine_capability(self, data: pd.DataFrame,
                                   specification_lower: float,
                                   specification_upper: float) -> Dict[str, float]:
        """Calculate machine capability (Cm, Cmk) for instantaneous reproducibility"""
        try:
            # For machine capability, we typically use consecutive measurements
            # under the same conditions (same operator, setup, etc.)
            values = data['value'].values

            if len(values) < 50:
                self.logger.warning("Machine capability studies typically require 50+ consecutive measurements")

            # Calculate machine capability using all variation
            machine_mean = np.mean(values)
            machine_std = np.std(values, ddof=1)

            process_range = specification_upper - specification_lower

            # Calculate Cm (Machine Capability)
            cm = process_range / (6 * machine_std) if machine_std > 0 else float('inf')

            # Calculate Cmk (Machine Capability accounting for centering)
            cmu = (specification_upper - machine_mean) / (3 * machine_std) if machine_std > 0 else float('inf')
            cml = (machine_mean - specification_lower) / (3 * machine_std) if machine_std > 0 else float('inf')
            cmk = min(cmu, cml)

            results = {
                'cm': cm,
                'cmk': cmk,
                'cmu': cmu,
                'cml': cml,
                'machine_mean': machine_mean,
                'machine_std': machine_std,
                'sample_size': len(values)
            }

            self.logger.info(f"Calculated machine capability: Cm={cm:.3f}, Cmk={cmk:.3f}")
            return results

        except Exception as e:
            self.logger.error(f"Error calculating machine capability: {e}")
            raise

    def generate_capability_report(self, capability_results: Dict[str, float],
                                 interpretations: Dict[str, str] = None) -> str:
        """Generate a comprehensive capability analysis report"""
        try:
            if interpretations is None:
                interpretations = self.interpret_capability_indices(capability_results)

            report = []
            report.append("=" * 70)
            report.append("PROCESS CAPABILITY ANALYSIS REPORT")
            report.append("=" * 70)

            # Basic Information
            report.append(f"Sample Size: {capability_results.get('sample_size', 'N/A'):,}")
            report.append(f"Process Mean: {capability_results.get('process_mean', 0):.4f}")
            report.append(f"Process Std Dev: {capability_results.get('process_std', 0):.4f}")
            report.append(f"Lower Spec Limit: {capability_results.get('specification_lower', 0):.4f}")
            report.append(f"Upper Spec Limit: {capability_results.get('specification_upper', 0):.4f}")
            report.append(f"Target Value: {capability_results.get('target_value', 0):.4f}")
            report.append("")

            # Capability Indices
            report.append("CAPABILITY INDICES")
            report.append("-" * 30)
            report.append(f"Cp (Potential Capability):     {capability_results.get('cp', 0):.3f}")
            report.append(f"  Interpretation: {interpretations.get('cp', 'N/A')}")
            report.append("")
            report.append(f"Cpk (Actual Capability):       {capability_results.get('cpk', 0):.3f}")
            report.append(f"  CPU: {capability_results.get('cpu', 0):.3f}")
            report.append(f"  CPL: {capability_results.get('cpl', 0):.3f}")
            report.append(f"  Interpretation: {interpretations.get('cpk', 'N/A')}")
            report.append("")
            report.append(f"Pp (Process Performance):       {capability_results.get('pp', 0):.3f}")
            report.append(f"Ppk (Process Performance):      {capability_results.get('ppk', 0):.3f}")
            report.append(f"Cpm (Taguchi Index):            {capability_results.get('cpm', 0):.3f}")
            report.append("")

            # Sigma Level and Defect Rates
            report.append("PROCESS PERFORMANCE")
            report.append("-" * 30)
            report.append(f"Sigma Level: {capability_results.get('sigma_level', 0):.2f}")
            report.append(f"  Interpretation: {interpretations.get('sigma_level', 'N/A')}")
            report.append("")
            report.append(f"Yield: {capability_results.get('yield_percentage', 0):.2f}%")
            report.append(f"Total DPMO: {capability_results.get('dpmo_total', 0):.0f}")
            report.append(f"  Lower Tail DPMO: {capability_results.get('dpmo_lower', 0):.0f}")
            report.append(f"  Upper Tail DPMO: {capability_results.get('dpmo_upper', 0):.0f}")
            report.append("")

            # Z-Scores
            report.append("STATISTICAL DETAILS")
            report.append("-" * 30)
            report.append(f"Z Lower: {capability_results.get('z_lower', 0):.3f}")
            report.append(f"Z Upper: {capability_results.get('z_upper', 0):.3f}")
            report.append("")

            # Overall Assessment
            report.append("OVERALL ASSESSMENT")
            report.append("-" * 30)
            report.append(interpretations.get('overall', 'No assessment available'))
            report.append("")

            # Recommendations
            report.append("RECOMMENDATIONS")
            report.append("-" * 30)
            cp = capability_results.get('cp', 0)
            cpk = capability_results.get('cpk', 0)

            if cp < 1.0:
                report.append("• Reduce process variation (improve Cp)")
                report.append("  - Review and standardize procedures")
                report.append("  - Improve machine maintenance")
                report.append("  - Reduce material variation")

            if cpk < cp and cpk < 1.33:
                report.append("• Improve process centering (improve Cpk)")
                report.append("  - Adjust process mean toward target")
                report.append("  - Investigate systematic bias")
                report.append("  - Calibrate measurement equipment")

            if capability_results.get('sigma_level', 0) < 4.0:
                report.append("• Consider Six Sigma improvement initiatives")
                report.append("  - Implement DMAIC methodology")
                report.append("  - Identify and eliminate special causes")
                report.append("  - Use statistical tools for process improvement")

            return "\n".join(report)

        except Exception as e:
            self.logger.error(f"Error generating capability report: {e}")
            raise

    def compare_capabilities(self, capabilities: Dict[str, Dict[str, float]]) -> pd.DataFrame:
        """Compare capability indices across different groups/time periods"""
        try:
            comparison_data = []

            for group_name, capability in capabilities.items():
                comparison_data.append({
                    'Group': group_name,
                    'Sample Size': capability.get('sample_size', 0),
                    'Mean': capability.get('process_mean', 0),
                    'Std Dev': capability.get('process_std', 0),
                    'Cp': capability.get('cp', 0),
                    'Cpk': capability.get('cpk', 0),
                    'Pp': capability.get('pp', 0),
                    'Ppk': capability.get('ppk', 0),
                    'Sigma Level': capability.get('sigma_level', 0),
                    'DPMO': capability.get('dpmo_total', 0),
                    'Yield %': capability.get('yield_percentage', 0)
                })

            df = pd.DataFrame(comparison_data)

            # Round numeric columns for better display
            numeric_columns = ['Mean', 'Std Dev', 'Cp', 'Cpk', 'Pp', 'Ppk', 'Sigma Level', 'DPMO', 'Yield %']
            for col in numeric_columns:
                if col in df.columns:
                    if col == 'DPMO':
                        df[col] = df[col].round(0)
                    elif col in ['Yield %']:
                        df[col] = df[col].round(2)
                    else:
                        df[col] = df[col].round(3)

            self.logger.info(f"Created capability comparison for {len(capabilities)} groups")
            return df

        except Exception as e:
            self.logger.error(f"Error comparing capabilities: {e}")
            raise