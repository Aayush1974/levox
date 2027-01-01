# ML Models Directory

This directory contains trained machine learning models for the Levox PII detection system.

## Model Files

- `levox_model.pkl` - Main XGBoost model for false positive reduction
- `model_metadata.json` - Model performance metrics and training information

## Model Format

Models are stored as Python pickle files containing:
- Trained XGBoost classifier
- Feature extractor (TF-IDF vectorizer)
- Feature scaler (StandardScaler)
- Label encoder
- Model metadata and performance metrics

## Training

The ML model is automatically trained on first use with embedded training data.
To retrain or fine-tune the model, use the `train_model()` method in the MLFilter class.

## Fallback

If ML libraries are not available, the system falls back to rule-based filtering.
