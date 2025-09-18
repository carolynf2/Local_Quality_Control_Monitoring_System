"""
Western Electric Rules implementation for Statistical Process Control
Detects patterns and special causes in control chart data
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Tuple, Optional

class WesternElectricRules:
    def __init__(self):
        """Initialize Western Electric Rules detector"""
        self.logger = logging.getLogger(__name__)
        self.rules = {
            'rule_1': 'One point beyond 3σ limits',
            'rule_2': 'Two out of three consecutive points beyond 2σ limits',
            'rule_3': 'Four out of five consecutive points beyond 1σ limits',
            'rule_4': 'Eight consecutive points on one side of center line',
            'rule_5': 'Six consecutive points increasing or decreasing',
            'rule_6': 'Fourteen consecutive points alternating up and down',
            'rule_7': 'Fifteen consecutive points within 1σ limits',
            'rule_8': 'Eight consecutive points beyond 1σ limits on both sides'
        }

    def calculate_zones(self, values: List[float], center_line: float, sigma: float) -> List[int]:
        """Calculate which zone each point falls into

        Returns:
            List of zone numbers:
            0: within 1σ (center zone)
            1: between 1σ and 2σ
            2: between 2σ and 3σ
            3: beyond 3σ
            Negative values indicate below center line
        """
        zones = []
        for value in values:
            deviation = abs(value - center_line)
            zone_size = deviation / sigma

            if zone_size > 3:
                zone = 3
            elif zone_size > 2:
                zone = 2
            elif zone_size > 1:
                zone = 1
            else:
                zone = 0

            # Make negative if below center line
            if value < center_line:
                zone = -zone

            zones.append(zone)

        return zones

    def rule_1_beyond_3sigma(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 1: One point beyond 3σ limits"""
        violations = []
        zones = self.calculate_zones(values, center_line, sigma)

        for i, zone in enumerate(zones):
            if abs(zone) >= 3:
                violations.append({
                    'rule': 'rule_1',
                    'point_index': i,
                    'value': values[i],
                    'zone': zone,
                    'description': f'Point beyond 3σ limit (Zone {zone})',
                    'severity': 'critical'
                })

        return violations

    def rule_2_two_of_three_beyond_2sigma(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 2: Two out of three consecutive points beyond 2σ limits on same side"""
        violations = []
        zones = self.calculate_zones(values, center_line, sigma)

        for i in range(len(zones) - 2):
            window = zones[i:i+3]

            # Check upper side (positive zones)
            upper_beyond_2sigma = sum(1 for z in window if z >= 2)
            if upper_beyond_2sigma >= 2:
                violations.append({
                    'rule': 'rule_2',
                    'point_index': i + 2,  # Report the last point in the pattern
                    'value': values[i + 2],
                    'pattern_start': i,
                    'pattern_end': i + 2,
                    'description': f'Two of three consecutive points beyond +2σ',
                    'severity': 'warning'
                })

            # Check lower side (negative zones)
            lower_beyond_2sigma = sum(1 for z in window if z <= -2)
            if lower_beyond_2sigma >= 2:
                violations.append({
                    'rule': 'rule_2',
                    'point_index': i + 2,
                    'value': values[i + 2],
                    'pattern_start': i,
                    'pattern_end': i + 2,
                    'description': f'Two of three consecutive points beyond -2σ',
                    'severity': 'warning'
                })

        return violations

    def rule_3_four_of_five_beyond_1sigma(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 3: Four out of five consecutive points beyond 1σ limits on same side"""
        violations = []
        zones = self.calculate_zones(values, center_line, sigma)

        for i in range(len(zones) - 4):
            window = zones[i:i+5]

            # Check upper side
            upper_beyond_1sigma = sum(1 for z in window if z >= 1)
            if upper_beyond_1sigma >= 4:
                violations.append({
                    'rule': 'rule_3',
                    'point_index': i + 4,
                    'value': values[i + 4],
                    'pattern_start': i,
                    'pattern_end': i + 4,
                    'description': f'Four of five consecutive points beyond +1σ',
                    'severity': 'warning'
                })

            # Check lower side
            lower_beyond_1sigma = sum(1 for z in window if z <= -1)
            if lower_beyond_1sigma >= 4:
                violations.append({
                    'rule': 'rule_3',
                    'point_index': i + 4,
                    'value': values[i + 4],
                    'pattern_start': i,
                    'pattern_end': i + 4,
                    'description': f'Four of five consecutive points beyond -1σ',
                    'severity': 'warning'
                })

        return violations

    def rule_4_eight_consecutive_same_side(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 4: Eight consecutive points on one side of center line"""
        violations = []

        # Track consecutive points on same side
        consecutive_above = 0
        consecutive_below = 0

        for i, value in enumerate(values):
            if value > center_line:
                consecutive_above += 1
                consecutive_below = 0
            elif value < center_line:
                consecutive_below += 1
                consecutive_above = 0
            else:
                consecutive_above = 0
                consecutive_below = 0

            if consecutive_above >= 8:
                violations.append({
                    'rule': 'rule_4',
                    'point_index': i,
                    'value': value,
                    'pattern_start': i - 7,
                    'pattern_end': i,
                    'description': f'Eight consecutive points above center line',
                    'severity': 'warning'
                })

            if consecutive_below >= 8:
                violations.append({
                    'rule': 'rule_4',
                    'point_index': i,
                    'value': value,
                    'pattern_start': i - 7,
                    'pattern_end': i,
                    'description': f'Eight consecutive points below center line',
                    'severity': 'warning'
                })

        return violations

    def rule_5_six_consecutive_trend(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 5: Six consecutive points increasing or decreasing"""
        violations = []

        for i in range(len(values) - 5):
            window = values[i:i+6]

            # Check for strictly increasing
            if all(window[j] < window[j+1] for j in range(5)):
                violations.append({
                    'rule': 'rule_5',
                    'point_index': i + 5,
                    'value': values[i + 5],
                    'pattern_start': i,
                    'pattern_end': i + 5,
                    'description': f'Six consecutive increasing points',
                    'severity': 'warning'
                })

            # Check for strictly decreasing
            elif all(window[j] > window[j+1] for j in range(5)):
                violations.append({
                    'rule': 'rule_5',
                    'point_index': i + 5,
                    'value': values[i + 5],
                    'pattern_start': i,
                    'pattern_end': i + 5,
                    'description': f'Six consecutive decreasing points',
                    'severity': 'warning'
                })

        return violations

    def rule_6_fourteen_alternating(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 6: Fourteen consecutive points alternating up and down"""
        violations = []

        if len(values) < 14:
            return violations

        for i in range(len(values) - 13):
            window = values[i:i+14]

            # Check alternating pattern
            alternating = True
            for j in range(12):
                # Check if the trend alternates
                trend1 = window[j+1] - window[j]
                trend2 = window[j+2] - window[j+1]

                # If trends have same sign (both positive or both negative), not alternating
                if trend1 * trend2 >= 0:
                    alternating = False
                    break

            if alternating:
                violations.append({
                    'rule': 'rule_6',
                    'point_index': i + 13,
                    'value': values[i + 13],
                    'pattern_start': i,
                    'pattern_end': i + 13,
                    'description': f'Fourteen consecutive alternating points',
                    'severity': 'info'
                })

        return violations

    def rule_7_fifteen_within_1sigma(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 7: Fifteen consecutive points within 1σ limits (lack of variation)"""
        violations = []
        zones = self.calculate_zones(values, center_line, sigma)

        for i in range(len(zones) - 14):
            window = zones[i:i+15]

            # Check if all points are within 1σ
            if all(abs(zone) == 0 for zone in window):
                violations.append({
                    'rule': 'rule_7',
                    'point_index': i + 14,
                    'value': values[i + 14],
                    'pattern_start': i,
                    'pattern_end': i + 14,
                    'description': f'Fifteen consecutive points within 1σ (lack of variation)',
                    'severity': 'info'
                })

        return violations

    def rule_8_eight_beyond_1sigma_both_sides(self, values: List[float], center_line: float, sigma: float) -> List[Dict]:
        """Rule 8: Eight consecutive points beyond 1σ limits on both sides"""
        violations = []
        zones = self.calculate_zones(values, center_line, sigma)

        for i in range(len(zones) - 7):
            window = zones[i:i+8]

            # Check if all points are beyond 1σ (any mix of positive and negative)
            beyond_1sigma = all(abs(zone) >= 1 for zone in window)

            # Must have points on both sides of center line
            has_positive = any(zone > 0 for zone in window)
            has_negative = any(zone < 0 for zone in window)

            if beyond_1sigma and has_positive and has_negative:
                violations.append({
                    'rule': 'rule_8',
                    'point_index': i + 7,
                    'value': values[i + 7],
                    'pattern_start': i,
                    'pattern_end': i + 7,
                    'description': f'Eight consecutive points beyond 1σ on both sides',
                    'severity': 'warning'
                })

        return violations

    def apply_all_rules(self, values: List[float], center_line: float, sigma: float,
                       rules_to_apply: List[str] = None) -> List[Dict]:
        """Apply all Western Electric Rules to the data"""
        if rules_to_apply is None:
            rules_to_apply = ['rule_1', 'rule_2', 'rule_3', 'rule_4', 'rule_5', 'rule_6', 'rule_7', 'rule_8']

        all_violations = []

        try:
            if 'rule_1' in rules_to_apply:
                all_violations.extend(self.rule_1_beyond_3sigma(values, center_line, sigma))

            if 'rule_2' in rules_to_apply:
                all_violations.extend(self.rule_2_two_of_three_beyond_2sigma(values, center_line, sigma))

            if 'rule_3' in rules_to_apply:
                all_violations.extend(self.rule_3_four_of_five_beyond_1sigma(values, center_line, sigma))

            if 'rule_4' in rules_to_apply:
                all_violations.extend(self.rule_4_eight_consecutive_same_side(values, center_line, sigma))

            if 'rule_5' in rules_to_apply:
                all_violations.extend(self.rule_5_six_consecutive_trend(values, center_line, sigma))

            if 'rule_6' in rules_to_apply:
                all_violations.extend(self.rule_6_fourteen_alternating(values, center_line, sigma))

            if 'rule_7' in rules_to_apply:
                all_violations.extend(self.rule_7_fifteen_within_1sigma(values, center_line, sigma))

            if 'rule_8' in rules_to_apply:
                all_violations.extend(self.rule_8_eight_beyond_1sigma_both_sides(values, center_line, sigma))

            # Sort violations by point index
            all_violations.sort(key=lambda x: x['point_index'])

            self.logger.info(f"Applied Western Electric Rules: found {len(all_violations)} violations")
            return all_violations

        except Exception as e:
            self.logger.error(f"Error applying Western Electric Rules: {e}")
            raise

    def analyze_control_chart(self, chart_data: Dict[str, Any], limits: Dict[str, float],
                            chart_type: str = 'xbar_r') -> Dict[str, List[Dict]]:
        """Analyze control chart data for Western Electric Rule violations"""
        try:
            analysis_results = {}

            if chart_type in ['xbar_r', 'xbar_s']:
                # Analyze X-bar chart
                if 'xbar_values' in chart_data:
                    xbar_values = chart_data['xbar_values']
                    xbar_center = limits['xbar_center']
                    xbar_sigma = (limits['xbar_ucl'] - xbar_center) / 3

                    xbar_violations = self.apply_all_rules(xbar_values, xbar_center, xbar_sigma)
                    analysis_results['xbar'] = xbar_violations

                # Analyze R or S chart
                if chart_type == 'xbar_r' and 'r_values' in chart_data:
                    r_values = chart_data['r_values']
                    r_center = limits['r_center']
                    r_sigma = (limits['r_ucl'] - r_center) / 3

                    r_violations = self.apply_all_rules(r_values, r_center, r_sigma)
                    analysis_results['r'] = r_violations

                elif chart_type == 'xbar_s' and 's_values' in chart_data:
                    s_values = chart_data['s_values']
                    s_center = limits['s_center']
                    s_sigma = (limits['s_ucl'] - s_center) / 3

                    s_violations = self.apply_all_rules(s_values, s_center, s_sigma)
                    analysis_results['s'] = s_violations

            elif chart_type == 'individuals':
                # Analyze individuals chart
                if 'individuals_values' in chart_data:
                    individuals_values = chart_data['individuals_values']
                    individuals_center = limits['individuals_center']
                    individuals_sigma = (limits['individuals_ucl'] - individuals_center) / 3

                    individuals_violations = self.apply_all_rules(individuals_values, individuals_center, individuals_sigma)
                    analysis_results['individuals'] = individuals_violations

                # Analyze moving range chart
                if 'mr_values' in chart_data:
                    mr_values = chart_data['mr_values']
                    mr_center = limits['mr_center']
                    mr_sigma = (limits['mr_ucl'] - mr_center) / 3

                    mr_violations = self.apply_all_rules(mr_values, mr_center, mr_sigma)
                    analysis_results['moving_range'] = mr_violations

            total_violations = sum(len(violations) for violations in analysis_results.values())
            self.logger.info(f"Control chart analysis complete: {total_violations} total violations found")

            return analysis_results

        except Exception as e:
            self.logger.error(f"Error analyzing control chart: {e}")
            raise

    def generate_violation_summary(self, violations: List[Dict]) -> Dict[str, Any]:
        """Generate a summary of rule violations"""
        try:
            if not violations:
                return {
                    'total_violations': 0,
                    'by_rule': {},
                    'by_severity': {},
                    'most_common_rule': None,
                    'critical_violations': 0
                }

            # Count violations by rule
            by_rule = {}
            for violation in violations:
                rule = violation['rule']
                by_rule[rule] = by_rule.get(rule, 0) + 1

            # Count violations by severity
            by_severity = {}
            for violation in violations:
                severity = violation.get('severity', 'unknown')
                by_severity[severity] = by_severity.get(severity, 0) + 1

            # Find most common rule
            most_common_rule = max(by_rule, key=by_rule.get) if by_rule else None

            # Count critical violations
            critical_violations = sum(1 for v in violations if v.get('severity') == 'critical')

            summary = {
                'total_violations': len(violations),
                'by_rule': by_rule,
                'by_severity': by_severity,
                'most_common_rule': most_common_rule,
                'critical_violations': critical_violations,
                'rule_descriptions': {rule: self.rules[rule] for rule in by_rule.keys()}
            }

            return summary

        except Exception as e:
            self.logger.error(f"Error generating violation summary: {e}")
            raise

    def prioritize_violations(self, violations: List[Dict]) -> List[Dict]:
        """Prioritize violations by severity and rule importance"""
        try:
            # Define priority weights (higher = more important)
            rule_weights = {
                'rule_1': 10,  # Most critical - beyond 3σ
                'rule_2': 8,   # High priority
                'rule_3': 7,   # High priority
                'rule_4': 6,   # Medium priority
                'rule_5': 5,   # Medium priority
                'rule_8': 4,   # Medium priority
                'rule_6': 3,   # Lower priority
                'rule_7': 2    # Informational
            }

            severity_weights = {
                'critical': 100,
                'warning': 50,
                'info': 10
            }

            # Calculate priority score for each violation
            for violation in violations:
                rule_weight = rule_weights.get(violation['rule'], 1)
                severity_weight = severity_weights.get(violation.get('severity', 'info'), 1)
                violation['priority_score'] = rule_weight + severity_weight

            # Sort by priority score (descending)
            prioritized = sorted(violations, key=lambda x: x['priority_score'], reverse=True)

            self.logger.info(f"Prioritized {len(violations)} violations")
            return prioritized

        except Exception as e:
            self.logger.error(f"Error prioritizing violations: {e}")
            raise