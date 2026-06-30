"""
NeuroTwin AI - Failure Prediction Agent.
Trains an offline machine learning model using Scikit-Learn (Random Forest)
to predict system failures and classify risk into Low, Medium, High, and Critical categories.
Saves and loads the serialized model, offering both training and inference methods.
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
from typing import Dict, Any, Tuple

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import MODEL_PARAMS
from utils.logger import logger

class FailurePredictionAgent:
    def __init__(self, model_path: str = None):
        self.model_path = model_path or MODEL_PARAMS["model_filename"]
        self.model = None
        self.feature_cols = [
            "CPU Usage", "Memory Usage", "Disk Usage", "Network Usage",
            "Response Time", "API Latency", "Database Connections", "Error Count"
        ]
        self.target_col = "Risk_Category"
        self.classes = ["Low Risk", "Medium Risk", "High Risk", "Critical Risk"]
        self._load_model()

    def _load_model(self):
        """Loads the serialized model if it exists."""
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                logger.info(f"Random Forest model loaded successfully from {self.model_path}")
            except Exception as e:
                logger.error(f"Failed to load serialized ML model: {e}. Re-training required.", exc_info=True)
                self.model = None

    def _prepare_labels(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineers the target risk categories based on metrics rules:
        - Critical (3): Down status, critical error counts, or extreme utilization
        - High (2): Degraded status, warning severity with high utilization, or elevated errors
        - Medium (1): Warning severity, moderate utilization, or low-level errors
        - Low (0): Normal operations
        """
        df_copy = df.copy()
        labels = []
        for _, row in df_copy.iterrows():
            cpu = float(row.get("CPU Usage", 0.0))
            mem = float(row.get("Memory Usage", 0.0))
            disk = float(row.get("Disk Usage", 0.0))
            errors = float(row.get("Error Count", 0.0))
            resp = float(row.get("Response Time", 0.0))
            status = row.get("Service Status", "Active")
            sev = row.get("Severity", "Info")

            if status == "Down" or sev == "Critical" or errors > 10 or (cpu > 95.0 and mem > 95.0):
                labels.append(3) # Critical
            elif status == "Degraded" or errors > 4 or cpu > 85.0 or mem > 88.0 or disk > 90.0:
                labels.append(2) # High
            elif sev == "Warning" or errors > 1 or cpu > 65.0 or mem > 70.0 or resp > 220.0:
                labels.append(1) # Medium
            else:
                labels.append(0) # Low
                
        df_copy[self.target_col] = labels
        return df_copy

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Trains the Random Forest classifier using Scikit-Learn.
        Evaluates the model and saves it to disk.
        """
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                return {"status": "error", "message": "Cannot train on empty DataFrame"}

            labeled_df = self._prepare_labels(df)
            
            # Split features and target
            X = labeled_df[self.feature_cols]
            y = labeled_df[self.target_col]
            
            # If there's only one class present (e.g. dummy data), synthetically ensure representation
            if len(y.unique()) < 2:
                dummy_records = []
                dummy_records.append([70.0, 75.0, 50.0, 30.0, 250.0, 80.0, 10, 2, 1])
                dummy_records.append([88.0, 90.0, 60.0, 40.0, 400.0, 150.0, 20, 5, 2])
                dummy_records.append([98.0, 98.0, 96.0, 80.0, 900.0, 450.0, 50, 15, 3])
                dummy_records.append([20.0, 40.0, 30.0, 10.0, 60.0, 20.0, 5, 0, 0])
                
                dummy_df = pd.DataFrame(dummy_records, columns=self.feature_cols + [self.target_col])
                X = pd.concat([X, dummy_df[self.feature_cols]], ignore_index=True)
                y = pd.concat([y, dummy_df[self.target_col]], ignore_index=True)

            # Determine if stratification is possible (all classes must have at least 2 members)
            class_counts = y.value_counts()
            can_stratify = len(class_counts) > 1 and class_counts.min() >= 2

            X_train, X_test, y_train, y_test = train_test_split(
                X, y, 
                test_size=MODEL_PARAMS["test_size"], 
                random_state=MODEL_PARAMS["random_state"],
                stratify=y if can_stratify else None
            )
            
            # Instantiate and train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=8,
                random_state=MODEL_PARAMS["random_state"],
                class_weight="balanced"
            )
            self.model.fit(X_train, y_train)
            
            # Predict & Evaluate
            y_pred = self.model.predict(X_test)
            acc = accuracy_score(y_test, y_pred)
            
            # Get unique classes present in true and predicted outputs to avoid target_names mismatch crash
            present_classes = sorted(np.unique(np.concatenate([y_test, y_pred])))
            target_names = [self.classes[i] for i in present_classes]
            
            report = classification_report(
                y_test, y_pred, 
                target_names=target_names, 
                labels=present_classes,
                output_dict=True,
                zero_division=0
            )
            
            # Save model to disk
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump(self.model, self.model_path)
            logger.info(f"Model trained and saved successfully to {self.model_path}. Accuracy: {acc*100:.2f}%")
            
            return {
                "status": "success",
                "accuracy": float(acc),
                "classification_report": report,
                "feature_importances": dict(zip(self.feature_cols, self.model.feature_importances_.tolist()))
            }
        except Exception as e:
            logger.error(f"Error during ML classifier model training: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

    def predict_risk(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """
        Predicts the risk category and probability for a single server metric record.
        """
        # Validate feature inputs
        sanitized_features = {}
        for col in self.feature_cols:
            sanitized_features[col] = float(feature_dict.get(col, 0.0))

        if self.model is None:
            # Fallback to rule-based classification if model is not trained yet
            return self._predict_fallback(sanitized_features)

        # Prepare input
        input_data = pd.DataFrame([sanitized_features])[self.feature_cols]
        
        try:
            probabilities = self.model.predict_proba(input_data)[0]
            pred_class_idx = int(np.argmax(probabilities))
            risk_label = self.classes[pred_class_idx]
            confidence = float(probabilities[pred_class_idx])
            
            # Map probabilities for UI display
            prob_dict = {self.classes[i]: float(probabilities[i]) for i in range(len(self.classes))}
            
            return {
                "risk_category": risk_label,
                "confidence": confidence,
                "probabilities": prob_dict,
                "using_ml": True
            }
        except Exception as e:
            logger.error(f"ML Inference error: {e}. Falling back to rules.", exc_info=True)
            return self._predict_fallback(sanitized_features)

    def _predict_fallback(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """Rule-based fallback for failure prediction when ML model is unavailable."""
        cpu = feature_dict.get("CPU Usage", 0.0)
        mem = feature_dict.get("Memory Usage", 0.0)
        disk = feature_dict.get("Disk Usage", 0.0)
        errs = feature_dict.get("Error Count", 0.0)
        rt = feature_dict.get("Response Time", 0.0)
        
        if cpu > 90.0 or mem > 95.0 or disk > 95.0 or errs > 8.0:
            cat = "Critical Risk"
            conf = 0.90
        elif cpu > 78.0 or mem > 85.0 or disk > 85.0 or errs > 3.0:
            cat = "High Risk"
            conf = 0.75
        elif cpu > 60.0 or mem > 70.0 or rt > 200.0 or errs > 1.0:
            cat = "Medium Risk"
            conf = 0.60
        else:
            cat = "Low Risk"
            conf = 0.95
            
        prob_dict = {c: 0.0 for c in self.classes}
        prob_dict[cat] = conf
        # distribute rest
        remaining = 1.0 - conf
        other_classes = [c for c in self.classes if c != cat]
        for c in other_classes:
            prob_dict[c] = remaining / len(other_classes)
            
        return {
            "risk_category": cat,
            "confidence": conf,
            "probabilities": prob_dict,
            "using_ml": False
        }

    def predict_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enriches a dataframe with risk category and confidence predictions.
        """
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                return df
                
            df_copy = df.copy()
            risks = []
            confidences = []
            
            for _, row in df_copy.iterrows():
                feat = {col: float(row.get(col, 0.0)) for col in self.feature_cols}
                pred = self.predict_risk(feat)
                risks.append(pred["risk_category"])
                confidences.append(pred["confidence"])
                
            df_copy["Predicted_Risk"] = risks
            df_copy["Prediction_Confidence"] = confidences
            return df_copy
        except Exception as e:
            logger.error(f"Error enriching dataframe predictions: {e}", exc_info=True)
            return df
