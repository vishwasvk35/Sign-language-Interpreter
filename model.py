# ===============================================================
#  TRAIN MODEL FOR FLEX + MPU6050 GLOVE DATA
#  Works with folder structure:
#  dataset/001/a.csv, dataset/001/b.csv, ...
# ===============================================================

import os
import pandas as pd
import joblib
import xgboost as xgb
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report

# ===============================================================
# 1. LOAD DATASET FROM FOLDERS
# ===============================================================

def load_dataset(dataset_path, sample_rate=10, max_samples_per_file=5000):
    """
    Loads all CSVs inside numbered folders with memory optimization.
    Label = filename without extension.
    
    Args:
        dataset_path: Path to dataset folder
        sample_rate: Keep every Nth row (default=10, keeps 10%)
        max_samples_per_file: Max rows to load per CSV (default=5000)
    """
    all_data = []
    
    # Define efficient dtypes to reduce memory
    dtype_dict = {
        "flex_1": "float32", "flex_2": "float32", "flex_3": "float32", 
        "flex_4": "float32", "flex_5": "float32",
        "ACCx": "float32", "ACCy": "float32", "ACCz": "float32",
        "GYRx": "float32", "GYRy": "float32", "GYRz": "float32"
    }

    for folder in sorted(os.listdir(dataset_path)):
        folder_path = os.path.join(dataset_path, folder)

        if not os.path.isdir(folder_path):
            continue

        print(f"\n📁 Reading folder: {folder}")

        for file in os.listdir(folder_path):
            if file.endswith(".csv"):
                label = file.replace(".csv", "").strip()
                file_path = os.path.join(folder_path, file)

                print(f"   ➜ Loading file: {file}   (label = {label})")

                # Read with efficient dtypes and in chunks
                try:
                    df = pd.read_csv(file_path, dtype=dtype_dict, nrows=max_samples_per_file)
                    
                    # Downsample: keep every Nth row
                    if sample_rate > 1:
                        df = df.iloc[::sample_rate].copy()
                    
                    df["label"] = label
                    all_data.append(df)
                    
                    print(f"      ✓ Loaded {len(df)} samples")
                    
                except Exception as e:
                    print(f"      ✗ Error loading {file}: {e}")
                    continue

    print("\n✅ Dataset loaded successfully.")
    
    # Concatenate with memory-efficient approach
    if all_data:
        result = pd.concat(all_data, ignore_index=True)
        # Force garbage collection of intermediate data
        all_data.clear()
        return result
    else:
        raise ValueError("No data loaded from dataset!")

# ===============================================================
# 2. LOAD YOUR DATASET
# ===============================================================

DATASET_PATH = r"D:\OneDrive\Desktop\college\sem 5\Microprocessor\project\ASL-Sensor-Dataglove-Dataset\ASL-Sensor-Dataglove-Dataset"     # <-- your dataset folder

# Load with memory optimization:
# sample_rate=10 means keep every 10th row (10% of data)
# max_samples_per_file=5000 limits rows per CSV
# Adjust these if you need more/less data
df = load_dataset(DATASET_PATH, sample_rate=10, max_samples_per_file=5000)

print("\nDataset shape:", df.shape)
print(df.head())

# ===============================================================
# 3. SELECT REQUIRED COLUMNS
# MAKE SURE THESE MATCH YOUR CSV FILE COLUMNS
# ===============================================================

required_columns = [
    "flex_1", "flex_2", "flex_3", "flex_4", "flex_5",
    "ACCx", "ACCy", "ACCz",
    "GYRx", "GYRy", "GYRz",
    "label"
]

# Filter columns
df = df[required_columns]
df = df.dropna()

# Convert to efficient float32 to save memory
for col in df.columns:
    if col != "label" and df[col].dtype == "float64":
        df[col] = df[col].astype("float32")

print("\n✔ Columns selected:", df.columns.tolist())
print(f"✔ Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

# ===============================================================
# 4. TRAIN/TEST SPLIT
# ===============================================================

X = df.drop("label", axis=1)
y = df["label"]

label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

print("\n📊 Train samples:", len(X_train))
print("📊 Test samples:", len(X_test))

# ===============================================================
# 5. TRAIN USING FAST GRID SEARCH
# ===============================================================

print("\n🚀 Starting Grid Search...")

model = xgb.XGBClassifier(random_state=42)

param_grid = {
    'n_estimators': [50, 100],
    'max_depth': [6, 10],
    'learning_rate': [0.1]
}

grid = GridSearchCV(
    model,
    param_grid,
    cv=3,
    scoring="accuracy",
    verbose=2,
    n_jobs=-1
)

grid.fit(X_train, y_train)

best_model = grid.best_estimator_

print("\n🎉 BEST PARAMS:", grid.best_params_)

# ===============================================================
# 6. EVALUATE MODEL
# ===============================================================

y_pred = best_model.predict(X_test)

acc = accuracy_score(y_test, y_pred)
print("\n===============================")
print("✅ FINAL MODEL ACCURACY:", acc)
print("===============================\n")

print("Classification Report:")
print(classification_report(
    label_encoder.inverse_transform(y_test),
    label_encoder.inverse_transform(y_pred)
))

# ===============================================================
# 7. SAVE MODEL + ENCODER
# ===============================================================

joblib.dump(best_model, "gesture_model.pkl")
joblib.dump(label_encoder, "label_encoder.pkl")

print("\n💾 Saved: gesture_model.pkl")
print("💾 Saved: label_encoder.pkl")
print("\n🎯 Training complete!")
