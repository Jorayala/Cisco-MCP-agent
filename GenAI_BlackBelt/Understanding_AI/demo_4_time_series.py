#!/usr/bin/env python3
"""
Demo 4: Time Series Forecasting - ML for Temporal Data
=======================================================

This script demonstrates time series forecasting concepts:
1. Time series data characteristics
2. Traditional statistical methods (Moving Average)
3. Machine Learning approach (feature engineering)

Real-world context: This is directly relevant to the Cisco Time Series 
Model used in our agent for predicting network metrics!

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)


def generate_network_metrics():
    """
    Generate synthetic network metrics data simulating CPU usage over time.
    Includes:
    - Trend (gradual increase due to more workloads)
    - Seasonality (daily patterns - high during work hours)
    - Noise (random fluctuations)
    """
    n_days = 30
    points_per_day = 24  # Hourly data
    total_points = n_days * points_per_day
    
    t = np.arange(total_points)
    
    # Components
    trend = 0.01 * t  # Slow upward trend
    
    # Daily seasonality (peak at hour 14, low at hour 3)
    hour = t % 24
    seasonality = 20 * np.sin(2 * np.pi * (hour - 6) / 24)
    
    # Weekly pattern (lower on weekends)
    day = (t // 24) % 7
    weekly = np.where((day == 5) | (day == 6), -10, 0)
    
    # Base level + noise
    base = 50
    noise = np.random.normal(0, 5, total_points)
    
    # Combine all components
    cpu_usage = base + trend + seasonality + weekly + noise
    cpu_usage = np.clip(cpu_usage, 0, 100)  # Keep between 0-100%
    
    return t, cpu_usage


def demo_time_series_components():
    """Visualize and explain time series components."""
    print("\n" + "="*60)
    print("TIME SERIES FUNDAMENTALS")
    print("="*60)
    
    print("\n📊 Generating synthetic network metrics (CPU usage)...")
    t, data = generate_network_metrics()
    
    print(f"   Data points: {len(data)}")
    print(f"   Time span: {len(data)//24} days")
    print(f"   Mean CPU: {np.mean(data):.1f}%")
    print(f"   Min/Max: {np.min(data):.1f}% / {np.max(data):.1f}%")
    
    # Decompose visually
    fig, axes = plt.subplots(4, 1, figsize=(14, 10))
    
    # Full series
    axes[0].plot(t, data, 'b-', linewidth=0.5, alpha=0.8)
    axes[0].set_ylabel('CPU %')
    axes[0].set_title('Complete Time Series (CPU Usage Over 30 Days)')
    axes[0].set_xlim(0, len(t))
    axes[0].grid(True, alpha=0.3)
    
    # Trend (moving average over 24 hours)
    window = 24
    trend = np.convolve(data, np.ones(window)/window, mode='valid')
    axes[1].plot(range(len(trend)), trend, 'r-', linewidth=1)
    axes[1].set_ylabel('Trend')
    axes[1].set_title('Trend Component (24-hour Moving Average)')
    axes[1].grid(True, alpha=0.3)
    
    # Daily pattern (average by hour)
    hourly_avg = [np.mean(data[i::24]) for i in range(24)]
    axes[2].bar(range(24), hourly_avg, color='green', alpha=0.7)
    axes[2].set_xlabel('Hour of Day')
    axes[2].set_ylabel('Avg CPU %')
    axes[2].set_title('Seasonality: Daily Pattern')
    axes[2].set_xticks(range(0, 24, 2))
    
    # Residuals (noise)
    residuals = data[window//2:-window//2+1] - trend
    axes[3].plot(range(len(residuals)), residuals, 'gray', linewidth=0.5, alpha=0.7)
    axes[3].set_xlabel('Time')
    axes[3].set_ylabel('Residual')
    axes[3].set_title('Noise/Residual Component')
    axes[3].axhline(y=0, color='red', linestyle='--')
    axes[3].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output_timeseries_components.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_timeseries_components.png")
    
    return t, data


def create_features(data, lookback=24):
    """
    Feature engineering for time series ML.
    
    Creates features from past values (lag features) and time-based features.
    This transforms the time series problem into a supervised learning problem!
    """
    X, y = [], []
    
    for i in range(lookback, len(data)):
        # Lag features (past N values)
        features = list(data[i-lookback:i])
        
        # Time-based features
        hour = i % 24
        day_of_week = (i // 24) % 7
        
        features.extend([
            hour,                              # Hour of day
            np.sin(2 * np.pi * hour / 24),    # Cyclical hour (sin)
            np.cos(2 * np.pi * hour / 24),    # Cyclical hour (cos)
            day_of_week,                       # Day of week
            1 if day_of_week >= 5 else 0,     # Is weekend
        ])
        
        X.append(features)
        y.append(data[i])
    
    return np.array(X), np.array(y)


def demo_forecasting_methods():
    """Compare different forecasting approaches."""
    print("\n" + "="*60)
    print("FORECASTING METHODS COMPARISON")
    print("="*60)
    
    t, data = generate_network_metrics()
    
    # Split data: 80% train, 20% test
    split_idx = int(len(data) * 0.8)
    train_data = data[:split_idx]
    test_data = data[split_idx:]
    
    print(f"\n📊 Train set: {len(train_data)} points")
    print(f"   Test set: {len(test_data)} points")
    
    results = {}
    
    # Method 1: Simple Moving Average
    print("\n📈 Method 1: Simple Moving Average")
    window = 24
    predictions_sma = []
    for i in range(len(test_data)):
        if i < window:
            pred = np.mean(train_data[-window+i:] if i > 0 else train_data[-window:])
        else:
            pred = np.mean(test_data[i-window:i])
        predictions_sma.append(pred)
    
    mae_sma = mean_absolute_error(test_data, predictions_sma)
    rmse_sma = np.sqrt(mean_squared_error(test_data, predictions_sma))
    print(f"   MAE: {mae_sma:.2f}, RMSE: {rmse_sma:.2f}")
    results['Moving Average'] = (predictions_sma, mae_sma)
    
    # Method 2: Linear Regression with features
    print("\n📈 Method 2: Linear Regression with Feature Engineering")
    lookback = 24
    X_train, y_train = create_features(train_data, lookback)
    
    # For test set, we need to include some training data for lookback
    full_test = np.concatenate([train_data[-lookback:], test_data])
    X_test, y_test = create_features(full_test, lookback)
    
    lr_model = LinearRegression()
    lr_model.fit(X_train, y_train)
    predictions_lr = lr_model.predict(X_test)
    
    mae_lr = mean_absolute_error(y_test, predictions_lr)
    rmse_lr = np.sqrt(mean_squared_error(y_test, predictions_lr))
    print(f"   MAE: {mae_lr:.2f}, RMSE: {rmse_lr:.2f}")
    results['Linear Regression'] = (predictions_lr, mae_lr)
    
    # Method 3: Random Forest
    print("\n📈 Method 3: Random Forest Regressor")
    rf_model = RandomForestRegressor(n_estimators=50, max_depth=10, random_state=42)
    rf_model.fit(X_train, y_train)
    predictions_rf = rf_model.predict(X_test)
    
    mae_rf = mean_absolute_error(y_test, predictions_rf)
    rmse_rf = np.sqrt(mean_squared_error(y_test, predictions_rf))
    print(f"   MAE: {mae_rf:.2f}, RMSE: {rmse_rf:.2f}")
    results['Random Forest'] = (predictions_rf, mae_rf)
    
    # Feature importance from Random Forest
    print("\n📊 Feature Importance (Random Forest):")
    feature_names = [f'lag_{i+1}' for i in range(lookback)]
    feature_names.extend(['hour', 'hour_sin', 'hour_cos', 'day_of_week', 'is_weekend'])
    
    importances = rf_model.feature_importances_
    indices = np.argsort(importances)[-10:][::-1]
    
    for i in indices:
        print(f"   {feature_names[i]:15s}: {importances[i]:.3f}")
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Plot 1: Full test comparison
    ax = axes[0, 0]
    ax.plot(test_data, 'b-', label='Actual', alpha=0.7, linewidth=0.8)
    ax.plot(predictions_sma, 'r--', label='Moving Avg', alpha=0.6)
    ax.set_title('All Predictions vs Actual')
    ax.set_xlabel('Time')
    ax.set_ylabel('CPU %')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 2: Zoomed view (last 72 hours)
    ax = axes[0, 1]
    zoom = 72
    ax.plot(range(zoom), test_data[-zoom:], 'b-', label='Actual', linewidth=1.5)
    ax.plot(range(zoom), predictions_lr[-zoom:], 'g--', label='Linear Reg', linewidth=1.5)
    ax.plot(range(zoom), predictions_rf[-zoom:], 'r--', label='Random Forest', linewidth=1.5)
    ax.set_title('Zoomed: Last 72 Hours')
    ax.set_xlabel('Time (hours)')
    ax.set_ylabel('CPU %')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 3: MAE Comparison
    ax = axes[1, 0]
    methods = list(results.keys())
    maes = [results[m][1] for m in methods]
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
    bars = ax.bar(methods, maes, color=colors)
    ax.set_ylabel('Mean Absolute Error')
    ax.set_title('Model Comparison (Lower is Better)')
    for bar, mae in zip(bars, maes):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f'{mae:.2f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 4: Feature importance
    ax = axes[1, 1]
    top_n = 8
    top_indices = np.argsort(importances)[-top_n:]
    top_names = [feature_names[i] for i in top_indices]
    top_values = importances[top_indices]
    ax.barh(range(top_n), top_values, color='steelblue')
    ax.set_yticks(range(top_n))
    ax.set_yticklabels(top_names)
    ax.set_xlabel('Importance')
    ax.set_title('Top Feature Importances\n(Random Forest)')
    
    plt.tight_layout()
    plt.savefig('output_timeseries_forecasting.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_timeseries_forecasting.png")
    
    return results


def explain_cisco_time_series_connection():
    """Explain how this connects to the Cisco Time Series Model."""
    print("\n" + "="*60)
    print("CONNECTION TO CISCO TIME SERIES MODEL")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │         CISCO TIME SERIES MODEL IN YOUR APPLICATION              │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  What We Just Demonstrated:                                      │
    │  ──────────────────────────                                      │
    │  • Basic time series concepts (trend, seasonality, noise)        │
    │  • Feature engineering from temporal data                        │
    │  • ML models for forecasting                                     │
    │                                                                  │
    │  How Cisco Time Series Model Extends This:                       │
    │  ─────────────────────────────────────────                       │
    │  • Multi-Resolution approach: captures patterns at different     │
    │    time scales (minutes, hours, days)                            │
    │  • Deep Learning: Uses neural networks for complex patterns      │
    │  • Uncertainty quantification: Provides confidence intervals     │
    │  • Anomaly detection: Identifies unusual patterns                │
    │                                                                  │
    │  In Your LangGraph Agent:                                        │
    │  ────────────────────────                                        │
    │                                                                  │
    │  User: "What will my server's CPU usage look like next week?"    │
    │           │                                                      │
    │           ↓                                                      │
    │  ┌─────────────────┐                                             │
    │  │  LangGraph Agent│ → Routes to forecasting tool                │
    │  └────────┬────────┘                                             │
    │           ↓                                                      │
    │  ┌─────────────────┐                                             │
    │  │ Cisco TS Model  │ → Generates predictions                     │
    │  └────────┬────────┘                                             │
    │           ↓                                                      │
    │  "Based on historical patterns, CPU will peak at 78% on         │
    │   Tuesday around 2 PM, with 95% confidence interval [72-84%]"   │
    │                                                                  │
    │  Real Applications in Networking:                                │
    │  ─────────────────────────────────                               │
    │  • Capacity planning: When do we need more resources?            │
    │  • Anomaly detection: Is current behavior unusual?               │
    │  • Proactive alerting: Warn before thresholds are breached       │
    │  • Cost optimization: Right-size based on predicted demand       │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def main():
    """Run all time series demonstrations."""
    print("\n" + "🧠"*30)
    print("\n   TIME SERIES FORECASTING DEMONSTRATION")
    print("   ML for Temporal Data")
    print("\n" + "🧠"*30)
    
    # Run demonstrations
    demo_time_series_components()
    demo_forecasting_methods()
    explain_cisco_time_series_connection()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_timeseries_components.png")
    print("   - output_timeseries_forecasting.png")
    print("\n💡 Key takeaways:")
    print("   1. Time series has special components: trend, seasonality, noise")
    print("   2. Feature engineering converts time series to supervised learning")
    print("   3. ML models can capture complex temporal patterns")
    print("   4. This is the foundation of network metric prediction!\n")


if __name__ == "__main__":
    main()


