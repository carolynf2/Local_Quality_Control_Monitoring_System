"""
SPC constants and formulas for Quality Control Monitoring System
Contains control chart constants and statistical formulas
"""

import math

# Control Chart Constants for X-bar and R Charts
XBAR_R_CONSTANTS = {
    2: {'A2': 1.880, 'D3': 0.000, 'D4': 3.267, 'd2': 1.128},
    3: {'A2': 1.023, 'D3': 0.000, 'D4': 2.574, 'd2': 1.693},
    4: {'A2': 0.729, 'D3': 0.000, 'D4': 2.282, 'd2': 2.059},
    5: {'A2': 0.577, 'D3': 0.000, 'D4': 2.114, 'd2': 2.326},
    6: {'A2': 0.483, 'D3': 0.000, 'D4': 2.004, 'd2': 2.534},
    7: {'A2': 0.419, 'D3': 0.076, 'D4': 1.924, 'd2': 2.704},
    8: {'A2': 0.373, 'D3': 0.136, 'D4': 1.864, 'd2': 2.847},
    9: {'A2': 0.337, 'D3': 0.184, 'D4': 1.816, 'd2': 2.970},
    10: {'A2': 0.308, 'D3': 0.223, 'D4': 1.777, 'd2': 3.078},
    11: {'A2': 0.285, 'D3': 0.256, 'D4': 1.744, 'd2': 3.173},
    12: {'A2': 0.266, 'D3': 0.283, 'D4': 1.717, 'd2': 3.258},
    13: {'A2': 0.249, 'D3': 0.307, 'D4': 1.693, 'd2': 3.336},
    14: {'A2': 0.235, 'D3': 0.328, 'D4': 1.672, 'd2': 3.407},
    15: {'A2': 0.223, 'D3': 0.347, 'D4': 1.653, 'd2': 3.472},
    16: {'A2': 0.212, 'D3': 0.363, 'D4': 1.637, 'd2': 3.532},
    17: {'A2': 0.203, 'D3': 0.378, 'D4': 1.622, 'd2': 3.588},
    18: {'A2': 0.194, 'D3': 0.391, 'D4': 1.609, 'd2': 3.640},
    19: {'A2': 0.187, 'D3': 0.403, 'D4': 1.597, 'd2': 3.689},
    20: {'A2': 0.180, 'D3': 0.415, 'D4': 1.585, 'd2': 3.735},
    21: {'A2': 0.173, 'D3': 0.425, 'D4': 1.575, 'd2': 3.778},
    22: {'A2': 0.167, 'D3': 0.434, 'D4': 1.566, 'd2': 3.819},
    23: {'A2': 0.162, 'D3': 0.443, 'D4': 1.557, 'd2': 3.858},
    24: {'A2': 0.157, 'D3': 0.451, 'D4': 1.549, 'd2': 3.895},
    25: {'A2': 0.153, 'D3': 0.459, 'D4': 1.541, 'd2': 3.931}
}

# Control Chart Constants for X-bar and S Charts
XBAR_S_CONSTANTS = {
    2: {'A3': 2.659, 'B3': 0.000, 'B4': 3.267, 'c4': 0.7979},
    3: {'A3': 1.954, 'B3': 0.000, 'B4': 2.568, 'c4': 0.8862},
    4: {'A3': 1.628, 'B3': 0.000, 'B4': 2.266, 'c4': 0.9213},
    5: {'A3': 1.427, 'B3': 0.000, 'B4': 2.089, 'c4': 0.9400},
    6: {'A3': 1.287, 'B3': 0.030, 'B4': 1.970, 'c4': 0.9515},
    7: {'A3': 1.182, 'B3': 0.118, 'B4': 1.882, 'c4': 0.9594},
    8: {'A3': 1.099, 'B3': 0.185, 'B4': 1.815, 'c4': 0.9650},
    9: {'A3': 1.032, 'B3': 0.239, 'B4': 1.761, 'c4': 0.9693},
    10: {'A3': 0.975, 'B3': 0.284, 'B4': 1.716, 'c4': 0.9727},
    11: {'A3': 0.927, 'B3': 0.321, 'B4': 1.679, 'c4': 0.9754},
    12: {'A3': 0.886, 'B3': 0.354, 'B4': 1.646, 'c4': 0.9776},
    13: {'A3': 0.850, 'B3': 0.382, 'B4': 1.618, 'c4': 0.9794},
    14: {'A3': 0.817, 'B3': 0.406, 'B4': 1.594, 'c4': 0.9810},
    15: {'A3': 0.789, 'B3': 0.428, 'B4': 1.572, 'c4': 0.9823},
    16: {'A3': 0.763, 'B3': 0.448, 'B4': 1.552, 'c4': 0.9835},
    17: {'A3': 0.739, 'B3': 0.466, 'B4': 1.534, 'c4': 0.9845},
    18: {'A3': 0.718, 'B3': 0.482, 'B4': 1.518, 'c4': 0.9854},
    19: {'A3': 0.698, 'B3': 0.497, 'B4': 1.503, 'c4': 0.9862},
    20: {'A3': 0.680, 'B3': 0.510, 'B4': 1.490, 'c4': 0.9869},
    21: {'A3': 0.663, 'B3': 0.523, 'B4': 1.477, 'c4': 0.9876},
    22: {'A3': 0.647, 'B3': 0.534, 'B4': 1.466, 'c4': 0.9882},
    23: {'A3': 0.633, 'B3': 0.545, 'B4': 1.455, 'c4': 0.9887},
    24: {'A3': 0.619, 'B3': 0.555, 'B4': 1.445, 'c4': 0.9892},
    25: {'A3': 0.606, 'B3': 0.565, 'B4': 1.435, 'c4': 0.9896}
}

# Control Chart Constants for Individual and Moving Range Charts
IMR_CONSTANTS = {
    'E2': 2.660,  # For individuals chart
    'D3': 0.000,  # For moving range chart (n=2)
    'D4': 3.267,  # For moving range chart (n=2)
    'd2': 1.128   # For moving range chart (n=2)
}

# Western Electric Rules
WESTERN_ELECTRIC_RULES = {
    'rule_1': 'One point beyond 3σ limits',
    'rule_2': 'Two out of three consecutive points beyond 2σ limits',
    'rule_3': 'Four out of five consecutive points beyond 1σ limits',
    'rule_4': 'Eight consecutive points on one side of center line',
    'rule_5': 'Six consecutive points increasing or decreasing',
    'rule_6': 'Fourteen consecutive points alternating up and down',
    'rule_7': 'Fifteen consecutive points within 1σ limits',
    'rule_8': 'Eight consecutive points beyond 1σ limits on both sides'
}

# Sigma levels for different zones
SIGMA_ZONES = {
    'zone_a': 3.0,  # Beyond 3σ
    'zone_b': 2.0,  # Between 2σ and 3σ
    'zone_c': 1.0,  # Between 1σ and 2σ
    'zone_center': 0.0  # Within 1σ
}

# Chart types
CHART_TYPES = {
    'xbar_r': 'X-bar and R Chart',
    'xbar_s': 'X-bar and S Chart',
    'individuals': 'Individual and Moving Range Chart',
    'p_chart': 'p Chart (Proportion)',
    'np_chart': 'np Chart (Count)',
    'c_chart': 'c Chart (Defects)',
    'u_chart': 'u Chart (Defects per Unit)'
}

# Default configuration values
DEFAULT_CONFIG = {
    'confidence_level': 0.9973,  # 3-sigma (99.73%)
    'sample_size': 5,
    'minimum_samples_for_limits': 25,
    'recalculate_limits_frequency': 'weekly',
    'outlier_detection_method': 'iqr',
    'alert_threshold': 'warning'
}

# Color scheme for charts
CHART_COLORS = {
    'data_points': '#1f77b4',
    'center_line': '#2ca02c',
    'control_limits': '#d62728',
    'specification_limits': '#ff7f0e',
    'out_of_control': '#d62728',
    'warning': '#ff7f0e',
    'normal': '#2ca02c',
    'background': '#f8f9fa'
}

# Statistical constants
STATISTICAL_CONSTANTS = {
    'normal_distribution_99_73': 2.997,  # 99.73% of normal distribution
    'normal_distribution_95': 1.96,     # 95% of normal distribution
    'normal_distribution_68': 1.0,      # 68% of normal distribution
    'sqrt_pi': math.sqrt(math.pi),
    'sqrt_2': math.sqrt(2)
}

# File formats and extensions
SUPPORTED_FILE_FORMATS = {
    '.csv': 'Comma Separated Values',
    '.xlsx': 'Excel Workbook',
    '.xls': 'Excel Legacy',
    '.json': 'JavaScript Object Notation'
}

# Database table names
TABLE_NAMES = {
    'measurements': 'measurements',
    'control_limits': 'control_limits',
    'alerts': 'alerts'
}

# Alert severity levels
ALERT_SEVERITY = {
    'critical': 'Critical - Immediate action required',
    'warning': 'Warning - Monitor closely',
    'info': 'Information - Trend noted'
}

# Export formats
EXPORT_FORMATS = {
    'csv': 'Comma Separated Values',
    'xlsx': 'Excel Workbook',
    'pdf': 'Portable Document Format',
    'png': 'Portable Network Graphics',
    'html': 'HyperText Markup Language',
    'json': 'JavaScript Object Notation'
}

def get_control_constants(chart_type: str, sample_size: int) -> dict:
    """Get control chart constants based on chart type and sample size"""
    if chart_type == 'xbar_r':
        return XBAR_R_CONSTANTS.get(sample_size, {})
    elif chart_type == 'xbar_s':
        return XBAR_S_CONSTANTS.get(sample_size, {})
    elif chart_type == 'individuals':
        return IMR_CONSTANTS
    else:
        return {}

def get_sigma_multiplier(confidence_level: float) -> float:
    """Get sigma multiplier for given confidence level"""
    if confidence_level >= 0.9973:
        return 3.0
    elif confidence_level >= 0.95:
        return 1.96
    elif confidence_level >= 0.68:
        return 1.0
    else:
        return 3.0  # Default to 3-sigma