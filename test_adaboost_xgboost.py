"""
Unit Tests - AdaBoost and XGBoost Models
=========================================

Test suite for the new AdaBoost and XGBoost implementations
"""

import unittest
import sys
import os
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from ml_model import MLModel


class TestAdaBoost(unittest.TestCase):
    """Tests for AdaBoost implementation"""
    
    @classmethod
    def setUpClass(cls):
        """Create synthetic dataset for testing"""
        X, y = make_classification(
            n_samples=500,
            n_features=20,
            n_informative=15,
            n_redundant=5,
            random_state=42
        )
        
        cls.X_train, cls.X_test, cls.y_train, cls.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        scaler = StandardScaler()
        cls.X_train = scaler.fit_transform(cls.X_train)
        cls.X_test = scaler.transform(cls.X_test)
    
    def test_adaboost_initialization(self):
        """Test AdaBoost model initialization"""
        model = MLModel(model_type='adaboost')
        self.assertEqual(model.model_type, 'adaboost')
        self.assertFalse(model.trained)
        self.assertIsNotNone(model.model)
    
    def test_adaboost_default_params(self):
        """Test AdaBoost default parameters"""
        model = MLModel(model_type='adaboost')
        self.assertIn('n_estimators', model.params)
        self.assertIn('learning_rate', model.params)
        self.assertIn('random_state', model.params)
        self.assertEqual(model.params['n_estimators'], 100)
        self.assertEqual(model.params['learning_rate'], 1.0)
    
    def test_adaboost_custom_params(self):
        """Test AdaBoost with custom parameters"""
        custom_params = {
            'n_estimators': 50,
            'learning_rate': 0.5,
            'random_state': 42
        }
        model = MLModel(model_type='adaboost', params=custom_params)
        self.assertEqual(model.params['n_estimators'], 50)
        self.assertEqual(model.params['learning_rate'], 0.5)
    
    def test_adaboost_training(self):
        """Test AdaBoost model training"""
        model = MLModel(model_type='adaboost')
        model.train(self.X_train, self.y_train)
        self.assertTrue(model.trained)
    
    def test_adaboost_prediction(self):
        """Test AdaBoost predictions"""
        model = MLModel(model_type='adaboost')
        model.train(self.X_train, self.y_train)
        
        predictions = model.predict(self.X_test[:10])
        self.assertEqual(len(predictions), 10)
        self.assertTrue(all(pred in [0, 1] for pred in predictions))
    
    def test_adaboost_evaluation(self):
        """Test AdaBoost evaluation metrics"""
        model = MLModel(model_type='adaboost')
        model.train(self.X_train, self.y_train)
        
        metrics = model.evaluate(self.X_test, self.y_test)
        
        self.assertIn('accuracy', metrics)
        self.assertIn('precision', metrics)
        self.assertIn('recall', metrics)
        self.assertIn('f1_score', metrics)
        self.assertIn('confusion_matrix', metrics)
        
        # Check metrics are in valid range [0, 1]
        self.assertGreaterEqual(metrics['accuracy'], 0)
        self.assertLessEqual(metrics['accuracy'], 1)
    
    def test_adaboost_predict_proba(self):
        """Test AdaBoost probability predictions"""
        model = MLModel(model_type='adaboost')
        model.train(self.X_train, self.y_train)
        
        proba = model.predict_proba(self.X_test[:5])
        self.assertEqual(len(proba), 5)
        # AdaBoost has predict_proba
        self.assertTrue(hasattr(model.model, 'predict_proba'))


class TestXGBoost(unittest.TestCase):
    """Tests for XGBoost implementation"""
    
    @classmethod
    def setUpClass(cls):
        """Create synthetic dataset for testing"""
        X, y = make_classification(
            n_samples=500,
            n_features=20,
            n_informative=15,
            n_redundant=5,
            random_state=42
        )
        
        cls.X_train, cls.X_test, cls.y_train, cls.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        scaler = StandardScaler()
        cls.X_train = scaler.fit_transform(cls.X_train)
        cls.X_test = scaler.transform(cls.X_test)
    
    def test_xgboost_initialization(self):
        """Test XGBoost model initialization"""
        try:
            model = MLModel(model_type='xgboost')
            self.assertEqual(model.model_type, 'xgboost')
            self.assertFalse(model.trained)
            self.assertIsNotNone(model.model)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_default_params(self):
        """Test XGBoost default parameters"""
        try:
            model = MLModel(model_type='xgboost')
            self.assertIn('n_estimators', model.params)
            self.assertIn('learning_rate', model.params)
            self.assertIn('max_depth', model.params)
            self.assertEqual(model.params['n_estimators'], 100)
            self.assertEqual(model.params['learning_rate'], 0.1)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_custom_params(self):
        """Test XGBoost with custom parameters"""
        try:
            custom_params = {
                'n_estimators': 200,
                'learning_rate': 0.05,
                'max_depth': 6,
                'random_state': 42
            }
            model = MLModel(model_type='xgboost', params=custom_params)
            self.assertEqual(model.params['n_estimators'], 200)
            self.assertEqual(model.params['learning_rate'], 0.05)
            self.assertEqual(model.params['max_depth'], 6)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_training(self):
        """Test XGBoost model training"""
        try:
            model = MLModel(model_type='xgboost')
            model.train(self.X_train, self.y_train)
            self.assertTrue(model.trained)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_prediction(self):
        """Test XGBoost predictions"""
        try:
            model = MLModel(model_type='xgboost')
            model.train(self.X_train, self.y_train)
            
            predictions = model.predict(self.X_test[:10])
            self.assertEqual(len(predictions), 10)
            self.assertTrue(all(pred in [0, 1] for pred in predictions))
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_evaluation(self):
        """Test XGBoost evaluation metrics"""
        try:
            model = MLModel(model_type='xgboost')
            model.train(self.X_train, self.y_train)
            
            metrics = model.evaluate(self.X_test, self.y_test)
            
            self.assertIn('accuracy', metrics)
            self.assertIn('precision', metrics)
            self.assertIn('recall', metrics)
            self.assertIn('f1_score', metrics)
            
            # Check metrics are in valid range [0, 1]
            self.assertGreaterEqual(metrics['accuracy'], 0)
            self.assertLessEqual(metrics['accuracy'], 1)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_predict_proba(self):
        """Test XGBoost probability predictions"""
        try:
            model = MLModel(model_type='xgboost')
            model.train(self.X_train, self.y_train)
            
            proba = model.predict_proba(self.X_test[:5])
            self.assertEqual(len(proba), 5)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise


class TestModelComparison(unittest.TestCase):
    """Tests for comparing AdaBoost and XGBoost"""
    
    @classmethod
    def setUpClass(cls):
        """Create synthetic dataset for testing"""
        X, y = make_classification(
            n_samples=500,
            n_features=20,
            n_informative=15,
            n_redundant=5,
            random_state=42
        )
        
        cls.X_train, cls.X_test, cls.y_train, cls.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        scaler = StandardScaler()
        cls.X_train = scaler.fit_transform(cls.X_train)
        cls.X_test = scaler.transform(cls.X_test)
    
    def test_adaboost_better_than_random(self):
        """Test that AdaBoost performs better than random guessing"""
        model = MLModel(model_type='adaboost')
        model.train(self.X_train, self.y_train)
        metrics = model.evaluate(self.X_test, self.y_test)
        
        # Should be much better than 50% (binary classification)
        self.assertGreater(metrics['accuracy'], 0.6)
    
    def test_xgboost_better_than_random(self):
        """Test that XGBoost performs better than random guessing"""
        try:
            model = MLModel(model_type='xgboost')
            model.train(self.X_train, self.y_train)
            metrics = model.evaluate(self.X_test, self.y_test)
            
            # Should be much better than 50% (binary classification)
            self.assertGreater(metrics['accuracy'], 0.6)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise
    
    def test_xgboost_comparable_to_adaboost(self):
        """Test that XGBoost performance is comparable to AdaBoost"""
        try:
            ada_model = MLModel(model_type='adaboost')
            ada_model.train(self.X_train, self.y_train)
            ada_metrics = ada_model.evaluate(self.X_test, self.y_test)
            
            xgb_model = MLModel(model_type='xgboost')
            xgb_model.train(self.X_train, self.y_train)
            xgb_metrics = xgb_model.evaluate(self.X_test, self.y_test)
            
            # Both should have reasonable accuracy
            self.assertGreater(ada_metrics['accuracy'], 0.6)
            self.assertGreater(xgb_metrics['accuracy'], 0.6)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise


class TestModelPersistence(unittest.TestCase):
    """Tests for saving and loading models"""
    
    @classmethod
    def setUpClass(cls):
        """Create synthetic dataset for testing"""
        X, y = make_classification(
            n_samples=300,
            n_features=10,
            n_informative=8,
            n_redundant=2,
            random_state=42
        )
        
        cls.X_train, cls.X_test, cls.y_train, cls.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
    
    def test_save_load_adaboost(self):
        """Test saving and loading AdaBoost model"""
        import tempfile
        
        # Train model
        model = MLModel(model_type='adaboost')
        model.train(self.X_train, self.y_train)
        original_predictions = model.predict(self.X_test[:5])
        
        # Save model
        with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
            temp_path = f.name
        
        try:
            model.save(temp_path)
            
            # Load model
            loaded_model = MLModel.load(temp_path)
            loaded_predictions = loaded_model.predict(self.X_test[:5])
            
            # Compare predictions
            np.testing.assert_array_equal(original_predictions, loaded_predictions)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_save_load_xgboost(self):
        """Test saving and loading XGBoost model"""
        try:
            import tempfile
            
            # Train model
            model = MLModel(model_type='xgboost')
            model.train(self.X_train, self.y_train)
            original_predictions = model.predict(self.X_test[:5])
            
            # Save model
            with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
                temp_path = f.name
            
            try:
                model.save(temp_path)
                
                # Load model
                loaded_model = MLModel.load(temp_path)
                loaded_predictions = loaded_model.predict(self.X_test[:5])
                
                # Compare predictions
                np.testing.assert_array_equal(original_predictions, loaded_predictions)
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
        except ValueError as e:
            if "XGBoost is not installed" in str(e):
                self.skipTest("XGBoost not installed")
            else:
                raise


# ============================================================================
# Main execution
# ============================================================================

if __name__ == '__main__':
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all tests
    suite.addTests(loader.loadTestsFromTestCase(TestAdaBoost))
    suite.addTests(loader.loadTestsFromTestCase(TestXGBoost))
    suite.addTests(loader.loadTestsFromTestCase(TestModelComparison))
    suite.addTests(loader.loadTestsFromTestCase(TestModelPersistence))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)

