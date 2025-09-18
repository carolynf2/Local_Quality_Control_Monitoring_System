"""
Interactive charting module for Quality Control Monitoring System
Creates SPC charts using Plotly for interactive visualization
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

from ..config.constants import CHART_COLORS

class SPCChartGenerator:
    def __init__(self):
        """Initialize SPC Chart Generator"""
        self.logger = logging.getLogger(__name__)
        self.colors = CHART_COLORS

    def create_xbar_r_chart(self, chart_data: Dict[str, Any], limits: Dict[str, float],
                           violations: Dict[str, List[Dict]] = None) -> go.Figure:
        """Create X-bar and R control charts"""
        try:
            # Create subplots
            fig = make_subplots(
                rows=2, cols=1,
                subplot_titles=['X-bar Chart (Sample Means)', 'R Chart (Sample Ranges)'],
                vertical_spacing=0.1,
                shared_xaxes=True
            )

            subgroup_numbers = chart_data['subgroup_numbers']
            xbar_values = chart_data['xbar_values']
            r_values = chart_data['r_values']

            # X-bar Chart
            fig.add_trace(
                go.Scatter(
                    x=subgroup_numbers,
                    y=xbar_values,
                    mode='lines+markers',
                    name='Sample Means',
                    line=dict(color=self.colors['data_points']),
                    marker=dict(size=6),
                    hovertemplate='Subgroup: %{x}<br>Mean: %{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )

            # Add control limits for X-bar chart
            self._add_control_limits(fig, subgroup_numbers, limits['xbar_ucl'],
                                   limits['xbar_lcl'], limits['xbar_center'], row=1)

            # R Chart
            fig.add_trace(
                go.Scatter(
                    x=subgroup_numbers,
                    y=r_values,
                    mode='lines+markers',
                    name='Sample Ranges',
                    line=dict(color=self.colors['data_points']),
                    marker=dict(size=6),
                    hovertemplate='Subgroup: %{x}<br>Range: %{y:.4f}<extra></extra>'
                ),
                row=2, col=1
            )

            # Add control limits for R chart
            self._add_control_limits(fig, subgroup_numbers, limits['r_ucl'],
                                   limits['r_lcl'], limits['r_center'], row=2)

            # Highlight violations if provided
            if violations:
                self._add_violation_markers(fig, violations, subgroup_numbers,
                                          xbar_values, r_values)

            # Update layout
            fig.update_layout(
                title='X-bar and R Control Chart',
                height=800,
                showlegend=True,
                template='plotly_white'
            )

            fig.update_xaxes(title_text='Subgroup Number', row=2, col=1)
            fig.update_yaxes(title_text='Sample Mean', row=1, col=1)
            fig.update_yaxes(title_text='Sample Range', row=2, col=1)

            return fig

        except Exception as e:
            self.logger.error(f"Error creating X-bar R chart: {e}")
            raise

    def create_individuals_chart(self, chart_data: Dict[str, Any], limits: Dict[str, float],
                               violations: Dict[str, List[Dict]] = None) -> go.Figure:
        """Create Individual and Moving Range charts"""
        try:
            # Create subplots
            fig = make_subplots(
                rows=2, cols=1,
                subplot_titles=['Individual Values Chart', 'Moving Range Chart'],
                vertical_spacing=0.1,
                shared_xaxes=True
            )

            individuals_values = chart_data['individuals_values']
            mr_values = chart_data['mr_values']
            point_numbers = list(range(1, len(individuals_values) + 1))
            mr_point_numbers = list(range(2, len(individuals_values) + 1))

            # Individual Values Chart
            fig.add_trace(
                go.Scatter(
                    x=point_numbers,
                    y=individuals_values,
                    mode='lines+markers',
                    name='Individual Values',
                    line=dict(color=self.colors['data_points']),
                    marker=dict(size=6),
                    hovertemplate='Point: %{x}<br>Value: %{y:.4f}<extra></extra>'
                ),
                row=1, col=1
            )

            # Add control limits for Individuals chart
            self._add_control_limits(fig, point_numbers, limits['individuals_ucl'],
                                   limits['individuals_lcl'], limits['individuals_center'], row=1)

            # Moving Range Chart
            fig.add_trace(
                go.Scatter(
                    x=mr_point_numbers,
                    y=mr_values,
                    mode='lines+markers',
                    name='Moving Range',
                    line=dict(color=self.colors['data_points']),
                    marker=dict(size=6),
                    hovertemplate='Point: %{x}<br>Moving Range: %{y:.4f}<extra></extra>'
                ),
                row=2, col=1
            )

            # Add control limits for MR chart
            self._add_control_limits(fig, mr_point_numbers, limits['mr_ucl'],
                                   limits['mr_lcl'], limits['mr_center'], row=2)

            # Highlight violations if provided
            if violations:
                self._add_imr_violation_markers(fig, violations, point_numbers,
                                              individuals_values, mr_values)

            # Update layout
            fig.update_layout(
                title='Individual and Moving Range Control Chart',
                height=800,
                showlegend=True,
                template='plotly_white'
            )

            fig.update_xaxes(title_text='Observation Number', row=2, col=1)
            fig.update_yaxes(title_text='Individual Value', row=1, col=1)
            fig.update_yaxes(title_text='Moving Range', row=2, col=1)

            return fig

        except Exception as e:
            self.logger.error(f"Error creating I-MR chart: {e}")
            raise

    def create_histogram(self, data: pd.DataFrame,
                        specification_lower: Optional[float] = None,
                        specification_upper: Optional[float] = None,
                        target_value: Optional[float] = None) -> go.Figure:
        """Create histogram with process distribution"""
        try:
            values = data['value'].dropna()

            fig = go.Figure()

            # Add histogram
            fig.add_trace(go.Histogram(
                x=values,
                nbinsx=30,
                name='Process Distribution',
                marker_color=self.colors['data_points'],
                opacity=0.7,
                histnorm='probability density'
            ))

            # Add normal distribution overlay
            x_range = np.linspace(values.min(), values.max(), 100)
            mean = values.mean()
            std = values.std()
            normal_y = (1 / (std * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_range - mean) / std) ** 2)

            fig.add_trace(go.Scatter(
                x=x_range,
                y=normal_y,
                mode='lines',
                name='Normal Distribution',
                line=dict(color='red', width=2)
            ))

            # Add specification limits
            if specification_lower is not None:
                fig.add_vline(
                    x=specification_lower,
                    line_dash="dash",
                    line_color=self.colors['specification_limits'],
                    annotation_text="LSL"
                )

            if specification_upper is not None:
                fig.add_vline(
                    x=specification_upper,
                    line_dash="dash",
                    line_color=self.colors['specification_limits'],
                    annotation_text="USL"
                )

            if target_value is not None:
                fig.add_vline(
                    x=target_value,
                    line_dash="dot",
                    line_color=self.colors['center_line'],
                    annotation_text="Target"
                )

            fig.update_layout(
                title='Process Distribution Histogram',
                xaxis_title='Measurement Value',
                yaxis_title='Probability Density',
                template='plotly_white',
                height=500
            )

            return fig

        except Exception as e:
            self.logger.error(f"Error creating histogram: {e}")
            raise

    def create_capability_chart(self, capability_results: Dict[str, float]) -> go.Figure:
        """Create process capability visualization"""
        try:
            fig = go.Figure()

            # Extract values
            process_mean = capability_results['process_mean']
            process_std = capability_results['process_std']
            spec_lower = capability_results['specification_lower']
            spec_upper = capability_results['specification_upper']
            target = capability_results['target_value']

            # Create x range for normal distribution
            x_range = np.linspace(spec_lower - 3*process_std, spec_upper + 3*process_std, 1000)
            y_normal = (1 / (process_std * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_range - process_mean) / process_std) ** 2)

            # Add process distribution
            fig.add_trace(go.Scatter(
                x=x_range,
                y=y_normal,
                mode='lines',
                fill='tonexty',
                name='Process Distribution',
                line=dict(color=self.colors['data_points']),
                fillcolor=f"rgba(31, 119, 180, 0.3)"
            ))

            # Add specification limits
            fig.add_vline(x=spec_lower, line_dash="dash", line_color='red',
                         annotation_text=f"LSL: {spec_lower}")
            fig.add_vline(x=spec_upper, line_dash="dash", line_color='red',
                         annotation_text=f"USL: {spec_upper}")
            fig.add_vline(x=target, line_dash="dot", line_color='green',
                         annotation_text=f"Target: {target}")

            # Add process mean
            fig.add_vline(x=process_mean, line_color='blue',
                         annotation_text=f"Process Mean: {process_mean:.3f}")

            # Add capability indices as text
            cp = capability_results['cp']
            cpk = capability_results['cpk']

            fig.add_annotation(
                x=0.02, y=0.98,
                xref="paper", yref="paper",
                text=f"Cp = {cp:.3f}<br>Cpk = {cpk:.3f}",
                showarrow=False,
                bgcolor="white",
                bordercolor="black",
                borderwidth=1
            )

            fig.update_layout(
                title='Process Capability Analysis',
                xaxis_title='Measurement Value',
                yaxis_title='Probability Density',
                template='plotly_white',
                height=500
            )

            return fig

        except Exception as e:
            self.logger.error(f"Error creating capability chart: {e}")
            raise

    def create_trend_chart(self, data: pd.DataFrame,
                          measurement_type: Optional[str] = None) -> go.Figure:
        """Create trend chart over time"""
        try:
            fig = go.Figure()

            # Sort by timestamp
            data_sorted = data.sort_values('timestamp')

            fig.add_trace(go.Scatter(
                x=data_sorted['timestamp'],
                y=data_sorted['value'],
                mode='lines+markers',
                name=f'Trend - {measurement_type or "Measurements"}',
                line=dict(color=self.colors['data_points']),
                marker=dict(size=4),
                hovertemplate='Time: %{x}<br>Value: %{y:.4f}<extra></extra>'
            ))

            # Add trend line
            x_numeric = np.arange(len(data_sorted))
            z = np.polyfit(x_numeric, data_sorted['value'], 1)
            p = np.poly1d(z)

            fig.add_trace(go.Scatter(
                x=data_sorted['timestamp'],
                y=p(x_numeric),
                mode='lines',
                name='Trend Line',
                line=dict(color='red', dash='dash'),
                hovertemplate='Trend: %{y:.4f}<extra></extra>'
            ))

            # Add specification limits if available
            if 'specification_lower' in data.columns and data['specification_lower'].notna().any():
                spec_lower = data['specification_lower'].iloc[0]
                fig.add_hline(y=spec_lower, line_dash="dash", line_color='orange',
                             annotation_text="LSL")

            if 'specification_upper' in data.columns and data['specification_upper'].notna().any():
                spec_upper = data['specification_upper'].iloc[0]
                fig.add_hline(y=spec_upper, line_dash="dash", line_color='orange',
                             annotation_text="USL")

            fig.update_layout(
                title=f'Trend Analysis - {measurement_type or "Measurements"}',
                xaxis_title='Time',
                yaxis_title='Measurement Value',
                template='plotly_white',
                height=500
            )

            return fig

        except Exception as e:
            self.logger.error(f"Error creating trend chart: {e}")
            raise

    def create_pareto_chart(self, data: Dict[str, int], title: str = "Pareto Chart") -> go.Figure:
        """Create Pareto chart for defect analysis"""
        try:
            # Sort data by count (descending)
            sorted_items = sorted(data.items(), key=lambda x: x[1], reverse=True)
            categories = [item[0] for item in sorted_items]
            counts = [item[1] for item in sorted_items]

            # Calculate cumulative percentages
            total = sum(counts)
            cumulative_counts = np.cumsum(counts)
            cumulative_percentages = (cumulative_counts / total) * 100

            # Create subplot with secondary y-axis
            fig = make_subplots(specs=[[{"secondary_y": True}]])

            # Add bar chart
            fig.add_trace(
                go.Bar(
                    x=categories,
                    y=counts,
                    name='Count',
                    marker_color=self.colors['data_points']
                ),
                secondary_y=False,
            )

            # Add cumulative percentage line
            fig.add_trace(
                go.Scatter(
                    x=categories,
                    y=cumulative_percentages,
                    mode='lines+markers',
                    name='Cumulative %',
                    line=dict(color='red', width=2),
                    marker=dict(size=8)
                ),
                secondary_y=True,
            )

            # Add 80% line
            fig.add_hline(y=80, line_dash="dash", line_color='green',
                         annotation_text="80%", secondary_y=True)

            # Update axes
            fig.update_xaxes(title_text="Categories")
            fig.update_yaxes(title_text="Count", secondary_y=False)
            fig.update_yaxes(title_text="Cumulative Percentage", secondary_y=True, range=[0, 100])

            fig.update_layout(
                title=title,
                template='plotly_white',
                height=500
            )

            return fig

        except Exception as e:
            self.logger.error(f"Error creating Pareto chart: {e}")
            raise

    def _add_control_limits(self, fig: go.Figure, x_values: List, ucl: float,
                           lcl: float, center: float, row: int = 1):
        """Add control limit lines to chart"""
        # Upper Control Limit
        fig.add_trace(
            go.Scatter(
                x=x_values,
                y=[ucl] * len(x_values),
                mode='lines',
                name='UCL',
                line=dict(color=self.colors['control_limits'], dash='dash'),
                showlegend=False,
                hovertemplate=f'UCL: {ucl:.4f}<extra></extra>'
            ),
            row=row, col=1
        )

        # Lower Control Limit
        fig.add_trace(
            go.Scatter(
                x=x_values,
                y=[lcl] * len(x_values),
                mode='lines',
                name='LCL',
                line=dict(color=self.colors['control_limits'], dash='dash'),
                showlegend=False,
                hovertemplate=f'LCL: {lcl:.4f}<extra></extra>'
            ),
            row=row, col=1
        )

        # Center Line
        fig.add_trace(
            go.Scatter(
                x=x_values,
                y=[center] * len(x_values),
                mode='lines',
                name='Center Line',
                line=dict(color=self.colors['center_line']),
                showlegend=False,
                hovertemplate=f'Center: {center:.4f}<extra></extra>'
            ),
            row=row, col=1
        )

    def _add_violation_markers(self, fig: go.Figure, violations: Dict[str, List[Dict]],
                              subgroup_numbers: List, xbar_values: List, r_values: List):
        """Add violation markers to X-bar R chart"""
        # X-bar violations
        if 'xbar' in violations:
            for violation in violations['xbar']:
                idx = violation['point_index']
                if idx < len(xbar_values):
                    fig.add_trace(
                        go.Scatter(
                            x=[subgroup_numbers[idx]],
                            y=[xbar_values[idx]],
                            mode='markers',
                            marker=dict(
                                color=self.colors['out_of_control'],
                                size=12,
                                symbol='x'
                            ),
                            name=f"Violation: {violation['rule']}",
                            showlegend=False,
                            hovertemplate=f"Violation: {violation['description']}<extra></extra>"
                        ),
                        row=1, col=1
                    )

        # R chart violations
        if 'r' in violations:
            for violation in violations['r']:
                idx = violation['point_index']
                if idx < len(r_values):
                    fig.add_trace(
                        go.Scatter(
                            x=[subgroup_numbers[idx]],
                            y=[r_values[idx]],
                            mode='markers',
                            marker=dict(
                                color=self.colors['out_of_control'],
                                size=12,
                                symbol='x'
                            ),
                            name=f"Violation: {violation['rule']}",
                            showlegend=False,
                            hovertemplate=f"Violation: {violation['description']}<extra></extra>"
                        ),
                        row=2, col=1
                    )

    def _add_imr_violation_markers(self, fig: go.Figure, violations: Dict[str, List[Dict]],
                                  point_numbers: List, individuals_values: List, mr_values: List):
        """Add violation markers to I-MR chart"""
        # Individuals violations
        if 'individuals' in violations:
            for violation in violations['individuals']:
                idx = violation['point_index']
                if idx < len(individuals_values):
                    fig.add_trace(
                        go.Scatter(
                            x=[point_numbers[idx]],
                            y=[individuals_values[idx]],
                            mode='markers',
                            marker=dict(
                                color=self.colors['out_of_control'],
                                size=12,
                                symbol='x'
                            ),
                            name=f"Violation: {violation['rule']}",
                            showlegend=False,
                            hovertemplate=f"Violation: {violation['description']}<extra></extra>"
                        ),
                        row=1, col=1
                    )

        # Moving range violations
        if 'moving_range' in violations:
            for violation in violations['moving_range']:
                idx = violation['point_index']
                if idx < len(mr_values):
                    fig.add_trace(
                        go.Scatter(
                            x=[idx + 2],  # MR points start from point 2
                            y=[mr_values[idx]],
                            mode='markers',
                            marker=dict(
                                color=self.colors['out_of_control'],
                                size=12,
                                symbol='x'
                            ),
                            name=f"Violation: {violation['rule']}",
                            showlegend=False,
                            hovertemplate=f"Violation: {violation['description']}<extra></extra>"
                        ),
                        row=2, col=1
                    )