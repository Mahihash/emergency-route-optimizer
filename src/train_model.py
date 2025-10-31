import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

# Load dataset
df = pd.read_csv("data/traffic_simulated.csv")

# Select input features and target
X = df[["hour", "traffic_density", "avg_speed", "is_peak_hour"]]
y = df["congestion_level"]

# Split data for training/testing
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Build and train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
r2 = r2_score(y_test, preds)

print(f"✅ Model trained!")
print(f"MAE: {mae:.2f}")
print(f"R²: {r2:.2f}")

# Save the trained model
joblib.dump(model, "models/congestion_model.pkl")
print("📦 Model saved to models/congestion_model.pkl")
