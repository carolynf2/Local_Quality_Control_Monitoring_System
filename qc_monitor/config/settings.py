"""
Configuration management for Quality Control Monitoring System
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class QCSettings:
    """Quality Control system settings"""
    # Database settings
    database_path: str = "qc_monitor.db"

    # Control chart settings
    default_chart_type: str = "xbar_r"
    default_sample_size: int = 5
    confidence_level: float = 0.9973  # 3-sigma
    rules_to_apply: list = None

    # Alert settings
    email_enabled: bool = False
    email_recipients: list = None
    alert_threshold: str = "warning"

    # Process limits settings
    recalculate_frequency: str = "weekly"
    minimum_samples: int = 25
    exclude_outliers: bool = True

    # Data retention
    data_retention_days: int = 365

    def __post_init__(self):
        if self.rules_to_apply is None:
            self.rules_to_apply = [1, 2, 3, 4]
        if self.email_recipients is None:
            self.email_recipients = []

class ConfigurationManager:
    def __init__(self, config_file: str = "qc_config.json"):
        """Initialize configuration manager"""
        self.config_file = Path(config_file)
        self.logger = logging.getLogger(__name__)
        self.settings = QCSettings()
        self.load_config()

    def load_config(self) -> bool:
        """Load configuration from file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)

                # Update settings with loaded data
                for key, value in config_data.items():
                    if hasattr(self.settings, key):
                        setattr(self.settings, key, value)

                self.logger.info(f"Configuration loaded from {self.config_file}")
                return True
            else:
                # Create default config file
                self.save_config()
                self.logger.info(f"Created default configuration file: {self.config_file}")
                return True

        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
            return False

    def save_config(self) -> bool:
        """Save current configuration to file"""
        try:
            config_data = {
                'database_path': self.settings.database_path,
                'default_chart_type': self.settings.default_chart_type,
                'default_sample_size': self.settings.default_sample_size,
                'confidence_level': self.settings.confidence_level,
                'rules_to_apply': self.settings.rules_to_apply,
                'email_enabled': self.settings.email_enabled,
                'email_recipients': self.settings.email_recipients,
                'alert_threshold': self.settings.alert_threshold,
                'recalculate_frequency': self.settings.recalculate_frequency,
                'minimum_samples': self.settings.minimum_samples,
                'exclude_outliers': self.settings.exclude_outliers,
                'data_retention_days': self.settings.data_retention_days
            }

            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)

            self.logger.info(f"Configuration saved to {self.config_file}")
            return True

        except Exception as e:
            self.logger.error(f"Error saving configuration: {e}")
            return False

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a specific setting value"""
        return getattr(self.settings, key, default)

    def set_setting(self, key: str, value: Any) -> bool:
        """Set a specific setting value"""
        try:
            if hasattr(self.settings, key):
                setattr(self.settings, key, value)
                return True
            else:
                self.logger.warning(f"Unknown setting: {key}")
                return False
        except Exception as e:
            self.logger.error(f"Error setting {key}: {e}")
            return False

    def update_settings(self, updates: Dict[str, Any]) -> bool:
        """Update multiple settings at once"""
        try:
            for key, value in updates.items():
                self.set_setting(key, value)

            self.save_config()
            return True

        except Exception as e:
            self.logger.error(f"Error updating settings: {e}")
            return False

    def reset_to_defaults(self) -> bool:
        """Reset all settings to defaults"""
        try:
            self.settings = QCSettings()
            self.save_config()
            self.logger.info("Configuration reset to defaults")
            return True

        except Exception as e:
            self.logger.error(f"Error resetting configuration: {e}")
            return False

    def validate_config(self) -> Dict[str, bool]:
        """Validate current configuration"""
        validation_results = {}

        # Validate sample size
        validation_results['sample_size'] = 2 <= self.settings.default_sample_size <= 25

        # Validate confidence level
        validation_results['confidence_level'] = 0.8 <= self.settings.confidence_level <= 0.9999

        # Validate chart type
        valid_chart_types = ['xbar_r', 'xbar_s', 'individuals', 'p_chart', 'c_chart']
        validation_results['chart_type'] = self.settings.default_chart_type in valid_chart_types

        # Validate minimum samples
        validation_results['minimum_samples'] = self.settings.minimum_samples >= 10

        # Validate data retention
        validation_results['data_retention'] = 30 <= self.settings.data_retention_days <= 3650

        return validation_results

    def get_config_summary(self) -> Dict[str, Any]:
        """Get a summary of current configuration"""
        return {
            'Database Path': self.settings.database_path,
            'Default Chart Type': self.settings.default_chart_type,
            'Sample Size': self.settings.default_sample_size,
            'Confidence Level': f"{self.settings.confidence_level:.4f}",
            'Western Electric Rules': self.settings.rules_to_apply,
            'Email Alerts': 'Enabled' if self.settings.email_enabled else 'Disabled',
            'Alert Threshold': self.settings.alert_threshold.title(),
            'Recalculate Frequency': self.settings.recalculate_frequency.title(),
            'Minimum Samples': self.settings.minimum_samples,
            'Exclude Outliers': 'Yes' if self.settings.exclude_outliers else 'No',
            'Data Retention (days)': self.settings.data_retention_days
        }