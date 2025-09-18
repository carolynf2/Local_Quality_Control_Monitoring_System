"""
Database storage module for Quality Control Monitoring System
Handles SQLite database operations for measurements and control limits
"""

import sqlite3
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

class QCDatabase:
    def __init__(self, db_path: str = "qc_monitor.db"):
        """Initialize database connection and create tables if they don't exist"""
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self.init_database()

    def init_database(self):
        """Create database tables if they don't exist"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Create measurements table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS measurements (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp DATETIME NOT NULL,
                        product_line VARCHAR(50) NOT NULL,
                        measurement_type VARCHAR(50) NOT NULL,
                        value REAL NOT NULL,
                        unit VARCHAR(20),
                        operator_id VARCHAR(20),
                        batch_id VARCHAR(50),
                        equipment_id VARCHAR(20),
                        specification_lower REAL,
                        specification_upper REAL,
                        target_value REAL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # Create control limits table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS control_limits (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_line VARCHAR(50) NOT NULL,
                        measurement_type VARCHAR(50) NOT NULL,
                        ucl REAL NOT NULL,
                        lcl REAL NOT NULL,
                        center_line REAL NOT NULL,
                        calculation_date DATETIME NOT NULL,
                        sample_size INTEGER NOT NULL,
                        chart_type VARCHAR(20) DEFAULT 'xbar_r',
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # Create alerts table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS alerts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp DATETIME NOT NULL,
                        product_line VARCHAR(50) NOT NULL,
                        measurement_type VARCHAR(50) NOT NULL,
                        alert_type VARCHAR(50) NOT NULL,
                        rule_violated VARCHAR(50),
                        value REAL,
                        severity VARCHAR(20) DEFAULT 'warning',
                        description TEXT,
                        acknowledged BOOLEAN DEFAULT FALSE,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # Create indices for better performance
                conn.execute("CREATE INDEX IF NOT EXISTS idx_measurements_timestamp ON measurements(timestamp)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_measurements_product_line ON measurements(product_line)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_measurements_type ON measurements(measurement_type)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp)")

                conn.commit()
                self.logger.info("Database initialized successfully")

        except sqlite3.Error as e:
            self.logger.error(f"Database initialization error: {e}")
            raise

    def insert_measurements(self, measurements_df: pd.DataFrame) -> int:
        """Insert measurements from DataFrame into database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Ensure timestamp is in correct format
                measurements_df['timestamp'] = pd.to_datetime(measurements_df['timestamp'])

                # Insert data
                rows_inserted = measurements_df.to_sql('measurements', conn, if_exists='append', index=False)

                self.logger.info(f"Inserted {len(measurements_df)} measurements into database")
                return len(measurements_df)

        except Exception as e:
            self.logger.error(f"Error inserting measurements: {e}")
            raise

    def get_measurements(self,
                        product_line: Optional[str] = None,
                        measurement_type: Optional[str] = None,
                        start_date: Optional[datetime] = None,
                        end_date: Optional[datetime] = None,
                        limit: Optional[int] = None) -> pd.DataFrame:
        """Retrieve measurements based on filters"""
        try:
            query = "SELECT * FROM measurements WHERE 1=1"
            params = []

            if product_line:
                query += " AND product_line = ?"
                params.append(product_line)

            if measurement_type:
                query += " AND measurement_type = ?"
                params.append(measurement_type)

            if start_date:
                query += " AND timestamp >= ?"
                params.append(start_date)

            if end_date:
                query += " AND timestamp <= ?"
                params.append(end_date)

            query += " ORDER BY timestamp DESC"

            if limit:
                query += f" LIMIT {limit}"

            with sqlite3.connect(self.db_path) as conn:
                df = pd.read_sql_query(query, conn, params=params)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                return df

        except Exception as e:
            self.logger.error(f"Error retrieving measurements: {e}")
            raise

    def save_control_limits(self, product_line: str, measurement_type: str,
                           ucl: float, lcl: float, center_line: float,
                           sample_size: int, chart_type: str = 'xbar_r') -> int:
        """Save control limits to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO control_limits
                    (product_line, measurement_type, ucl, lcl, center_line,
                     calculation_date, sample_size, chart_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (product_line, measurement_type, ucl, lcl, center_line,
                      datetime.now(), sample_size, chart_type))

                limit_id = cursor.lastrowid
                conn.commit()

                self.logger.info(f"Saved control limits for {product_line} - {measurement_type}")
                return limit_id

        except Exception as e:
            self.logger.error(f"Error saving control limits: {e}")
            raise

    def get_latest_control_limits(self, product_line: str, measurement_type: str) -> Optional[Dict]:
        """Get the most recent control limits for a product line and measurement type"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT * FROM control_limits
                    WHERE product_line = ? AND measurement_type = ?
                    ORDER BY calculation_date DESC
                    LIMIT 1
                """, (product_line, measurement_type))

                row = cursor.fetchone()
                if row:
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, row))
                return None

        except Exception as e:
            self.logger.error(f"Error retrieving control limits: {e}")
            raise

    def insert_alert(self, product_line: str, measurement_type: str,
                    alert_type: str, rule_violated: str, value: float,
                    severity: str = 'warning', description: str = '') -> int:
        """Insert an alert into the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO alerts
                    (timestamp, product_line, measurement_type, alert_type,
                     rule_violated, value, severity, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (datetime.now(), product_line, measurement_type, alert_type,
                      rule_violated, value, severity, description))

                alert_id = cursor.lastrowid
                conn.commit()

                self.logger.info(f"Inserted alert: {alert_type} for {product_line}")
                return alert_id

        except Exception as e:
            self.logger.error(f"Error inserting alert: {e}")
            raise

    def get_recent_alerts(self, hours: int = 24, acknowledged: bool = False) -> pd.DataFrame:
        """Get recent alerts from the database"""
        try:
            query = """
                SELECT * FROM alerts
                WHERE timestamp >= datetime('now', '-{} hours')
                AND acknowledged = ?
                ORDER BY timestamp DESC
            """.format(hours)

            with sqlite3.connect(self.db_path) as conn:
                df = pd.read_sql_query(query, conn, params=[acknowledged])
                if not df.empty:
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                return df

        except Exception as e:
            self.logger.error(f"Error retrieving alerts: {e}")
            raise

    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                stats = {}

                # Count measurements
                cursor = conn.execute("SELECT COUNT(*) FROM measurements")
                stats['total_measurements'] = cursor.fetchone()[0]

                # Count control limits
                cursor = conn.execute("SELECT COUNT(*) FROM control_limits")
                stats['total_control_limits'] = cursor.fetchone()[0]

                # Count alerts
                cursor = conn.execute("SELECT COUNT(*) FROM alerts")
                stats['total_alerts'] = cursor.fetchone()[0]

                # Get date range
                cursor = conn.execute("SELECT MIN(timestamp), MAX(timestamp) FROM measurements")
                date_range = cursor.fetchone()
                stats['date_range'] = {
                    'start': date_range[0],
                    'end': date_range[1]
                }

                # Get product lines
                cursor = conn.execute("SELECT DISTINCT product_line FROM measurements")
                stats['product_lines'] = [row[0] for row in cursor.fetchall()]

                # Get measurement types
                cursor = conn.execute("SELECT DISTINCT measurement_type FROM measurements")
                stats['measurement_types'] = [row[0] for row in cursor.fetchall()]

                return stats

        except Exception as e:
            self.logger.error(f"Error retrieving database stats: {e}")
            raise

    def cleanup_old_data(self, days_to_keep: int = 365):
        """Remove old data beyond the specified number of days"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Remove old measurements
                cursor = conn.execute("""
                    DELETE FROM measurements
                    WHERE timestamp < datetime('now', '-{} days')
                """.format(days_to_keep))
                measurements_deleted = cursor.rowcount

                # Remove old alerts
                cursor = conn.execute("""
                    DELETE FROM alerts
                    WHERE timestamp < datetime('now', '-{} days')
                """.format(days_to_keep))
                alerts_deleted = cursor.rowcount

                conn.commit()

                self.logger.info(f"Cleanup completed: {measurements_deleted} measurements, "
                               f"{alerts_deleted} alerts deleted")

                return {
                    'measurements_deleted': measurements_deleted,
                    'alerts_deleted': alerts_deleted
                }

        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            raise