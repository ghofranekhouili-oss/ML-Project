import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import os

class DataProcessor:
    """Handle data loading, preprocessing, and feature engineering"""
    
    def __init__(self):
        self.data = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_names = None
        self.target_column = None
        
    def load_data(self, filepath):
        """Load CSV data"""
        try:
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"File not found: {filepath}")
            
            self.data = pd.read_csv(filepath)
            return {
                'shape': self.data.shape,
                'columns': list(self.data.columns),
                'dtypes': self.data.dtypes.astype(str).to_dict(),
                'missing_values': self.data.isnull().sum().to_dict()
            }
        except Exception as e:
            raise Exception(f"Error loading data: {str(e)}")
    
    def get_preview(self, rows=5, cols=5):
        """Get data preview"""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        preview_data = self.data.iloc[:rows, :cols]
        return {
            'shape': self.data.shape,
            'preview': preview_data.to_dict('records'),
            'columns': list(self.data.columns),
            'dtypes': {col: str(dtype) for col, dtype in self.data.dtypes.items()}
        }
    
    def prepare_data(self, target_column, test_size=0.2, scale=True):
        """Prepare data for ML: split, encode, scale"""
        try:
            if self.data is None:
                raise ValueError("Data not loaded. Call load_data() first.")
            
            if target_column not in self.data.columns:
                raise ValueError(f"Target column '{target_column}' not found")
            
            self.target_column = target_column
            
            # Separate features and target
            X = self.data.drop(columns=[target_column])
            y = self.data[target_column]
            
            # Handle categorical columns
            categorical_cols = X.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col].astype(str))
                self.label_encoders[col] = le
            
            # Handle missing values
            imputer = SimpleImputer(strategy='mean')
            X = pd.DataFrame(imputer.fit_transform(X), columns=X.columns)
            
            # Encode target if categorical
            if y.dtype == 'object':
                le = LabelEncoder()
                y = le.fit_transform(y)
                self.label_encoders['target'] = le
            
            # Store feature names
            self.feature_names = list(X.columns)
            
            # Train-test split
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )
            
            # Scale if requested
            if scale:
                self.scaler = StandardScaler()
                self.X_train = self.scaler.fit_transform(self.X_train)
                self.X_test = self.scaler.transform(self.X_test)
            
            return {
                'status': 'success',
                'X_train_shape': self.X_train.shape,
                'X_test_shape': self.X_test.shape,
                'y_train_shape': self.y_train.shape,
                'feature_names': self.feature_names,
                'classes': len(np.unique(self.y_train))
            }
        except Exception as e:
            raise Exception(f"Error preparing data: {str(e)}")
    
    def get_statistics(self):
        """Get data statistics"""
        if self.data is None:
            raise ValueError("Data not loaded")
        
        stats = {}
        for col in self.data.columns:
            if self.data[col].dtype in ['int64', 'float64']:
                stats[col] = {
                    'mean': float(self.data[col].mean()),
                    'std': float(self.data[col].std()),
                    'min': float(self.data[col].min()),
                    'max': float(self.data[col].max())
                }
        
        return stats
