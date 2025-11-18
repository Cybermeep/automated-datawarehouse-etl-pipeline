"""
Data Quality Auditor for automated data validation and reporting
"""
import pandas as pd
import numpy as np
from scipy import stats
import json
from datetime import datetime
from typing import Dict, List, Any, Tuple
import logging

logger = logging.getLogger(__name__)

class DataQualityAuditor:
    def __init__(self):
        self.reports = []
    
    def audit_dataframe(self, df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
        """Comprehensive data quality audit for a DataFrame"""
        report = {
            'dataset_name': dataset_name,
            'timestamp': datetime.now().isoformat(),
            'summary': {},
            'details': {}
        }
        
        try:
            # Basic statistics
            report['summary']['total_records'] = len(df)
            report['summary']['total_columns'] = len(df.columns)
            
            # Data completeness
            completeness = self._check_completeness(df)
            report['details']['completeness'] = completeness
            
            # Data validity
            validity = self._check_validity(df)
            report['details']['validity'] = validity
            
            # Data consistency
            consistency = self._check_consistency(df)
            report['details']['consistency'] = consistency
            
            # Outlier detection
            outliers = self._detect_outliers(df)
            report['details']['outliers'] = outliers
            
            # Data patterns
            patterns = self._analyze_patterns(df)
            report['details']['patterns'] = patterns
            
            # Calculate overall quality score
            quality_score = self._calculate_quality_score(report)
            report['summary']['quality_score'] = quality_score
            
            logger.info(f"Data quality audit completed for {dataset_name}: Score {quality_score:.2f}")
            
        except Exception as e:
            logger.error(f"Data quality audit failed for {dataset_name}: {e}")
            report['error'] = str(e)
            
        return report
    
    def _check_completeness(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check for missing values and data completeness"""
        completeness = {
            'missing_values': {},
            'completeness_rate': 0,
            'complete_columns': []
        }
        
        total_cells = df.size
        missing_cells = df.isnull().sum().sum()
        completeness_rate = (1 - missing_cells / total_cells) * 100
        
        completeness['completeness_rate'] = completeness_rate
        
        # Check each column
        for column in df.columns:
            missing_count = df[column].isnull().sum()
            missing_percent = (missing_count / len(df)) * 100
            
            completeness['missing_values'][column] = {
                'missing_count': int(missing_count),
                'missing_percent': round(missing_percent, 2)
            }
            
            if missing_percent == 0:
                completeness['complete_columns'].append(column)
        
        return completeness
    
    def _check_validity(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check data validity and constraints"""
        validity = {
            'invalid_values': {},
            'data_types': {},
            'constraint_violations': {}
        }
        
        for column in df.columns:
            col_data = df[column]
            validity['data_types'][column] = str(col_data.dtype)
            
            # Check for negative values in numeric columns
            if pd.api.types.is_numeric_dtype(col_data):
                negative_count = (col_data < 0).sum()
                if negative_count > 0:
                    validity['invalid_values'][column] = {
                        'issue': 'negative_values',
                        'count': int(negative_count)
                    }
            
            # Check for empty strings
            if pd.api.types.is_string_dtype(col_data):
                empty_count = (col_data == '').sum()
                if empty_count > 0:
                    validity['invalid_values'][column] = {
                        'issue': 'empty_strings',
                        'count': int(empty_count)
                    }
        
        return validity
    
    def _check_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check data consistency and uniqueness"""
        consistency = {
            'duplicate_records': len(df[df.duplicated()]),
            'unique_values': {},
            'cardinality': {}
        }
        
        for column in df.columns:
            unique_count = df[column].nunique()
            total_count = len(df[column])
            cardinality = unique_count / total_count if total_count > 0 else 0
            
            consistency['unique_values'][column] = int(unique_count)
            consistency['cardinality'][column] = round(cardinality, 4)
        
        return consistency
    
    def _detect_outliers(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect outliers in numeric columns using IQR method"""
        outliers = {
            'columns_analyzed': [],
            'outlier_details': {}
        }
        
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        
        for column in numeric_columns:
            col_data = df[column].dropna()
            
            if len(col_data) == 0:
                continue
                
            Q1 = col_data.quantile(0.25)
            Q3 = col_data.quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outlier_count = ((col_data < lower_bound) | (col_data > upper_bound)).sum()
            outlier_percent = (outlier_count / len(col_data)) * 100
            
            outliers['columns_analyzed'].append(column)
            outliers['outlier_details'][column] = {
                'outlier_count': int(outlier_count),
                'outlier_percent': round(outlier_percent, 2),
                'lower_bound': round(lower_bound, 2),
                'upper_bound': round(upper_bound, 2)
            }
        
        return outliers
    
    def _analyze_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze data patterns and distributions"""
        patterns = {
            'numeric_summary': {},
            'categorical_summary': {}
        }
        
        # Numeric columns summary
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for column in numeric_columns:
            col_data = df[column].dropna()
            patterns['numeric_summary'][column] = {
                'mean': round(col_data.mean(), 2),
                'median': round(col_data.median(), 2),
                'std': round(col_data.std(), 2),
                'min': round(col_data.min(), 2),
                'max': round(col_data.max(), 2)
            }
        
        # Categorical columns summary
        categorical_columns = df.select_dtypes(include=['object']).columns
        for column in categorical_columns:
            value_counts = df[column].value_counts()
            patterns['categorical_summary'][column] = {
                'top_value': value_counts.index[0] if len(value_counts) > 0 else None,
                'top_count': int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                'unique_values': len(value_counts)
            }
        
        return patterns
    
    def _calculate_quality_score(self, report: Dict[str, Any]) -> float:
        """Calculate overall data quality score (0-100)"""
        weights = {
            'completeness': 0.3,
            'validity': 0.3,
            'consistency': 0.2,
            'outliers': 0.2
        }
        
        score = 0
        
        # Completeness score
        completeness_rate = report['details']['completeness']['completeness_rate']
        score += (completeness_rate / 100) * weights['completeness'] * 100
        
        # Validity score (penalize for invalid values)
        validity_issues = len(report['details']['validity']['invalid_values'])
        max_columns = report['summary']['total_columns']
        validity_score = max(0, 100 - (validity_issues / max_columns * 100)) if max_columns > 0 else 100
        score += validity_score * weights['validity']
        
        # Consistency score (penalize for duplicates)
        duplicate_records = report['details']['consistency']['duplicate_records']
        total_records = report['summary']['total_records']
        consistency_score = max(0, 100 - (duplicate_records / total_records * 100)) if total_records > 0 else 100
        score += consistency_score * weights['consistency']
        
        # Outlier score (penalize for high outlier percentage)
        outlier_details = report['details']['outliers']['outlier_details']
        if outlier_details:
            avg_outlier_percent = np.mean([v['outlier_percent'] for v in outlier_details.values()])
            outlier_score = max(0, 100 - avg_outlier_percent)
        else:
            outlier_score = 100
        score += outlier_score * weights['outliers']
        
        return round(score, 2)
    
    def save_report(self, reports: List[Dict], output_path: str):
    """Save data quality reports to file with proper JSON serialization"""
    try:
        # Convert NumPy types to native Python types for JSON serialization
        def convert_numpy_types(obj):
            if isinstance(obj, (np.integer, np.floating)):
                return obj.item()  # Convert numpy types to native Python types
            elif isinstance(obj, np.ndarray):
                return obj.tolist()  # Convert numpy arrays to lists
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            elif isinstance(obj, (pd.Timestamp, datetime)):
                return obj.isoformat()  # Convert timestamps to strings
            else:
                return obj

        report_data = {
            'generated_at': datetime.now().isoformat(),
            'reports': convert_numpy_types(reports)
        }
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        print(f"✅ Data quality report saved to {output_path}")
        
    except Exception as e:
        print(f"❌ Failed to save quality report: {e}")
        # Don't raise the error, just log it so the pipeline continues

# Example usage
if __name__ == "__main__":
    # Sample usage
    sample_data = pd.DataFrame({
        'numeric_col': [1, 2, 3, 4, 5, 100],  # Contains outlier
        'categorical_col': ['A', 'B', 'A', None, 'C', 'A'],  # Contains missing value
        'date_col': pd.date_range('2023-01-01', periods=6)
    })
    
    auditor = DataQualityAuditor()
    report = auditor.audit_dataframe(sample_data, 'sample_dataset')
    print(f"Quality Score: {report['summary']['quality_score']}")