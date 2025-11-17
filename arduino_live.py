import serial
import joblib
import numpy as np
import time

# ------------------------------
# Load trained model + encoder
# ------------------------------
model = joblib.load("gesture_model.pkl")
label_encoder = joblib.load("label_encoder.pkl")

# ------------------------------
# Configure Arduino Serial
# ------------------------------
SERIAL_PORT = "COM7"    # ← change this
BAUD_RATE = 115200

print("Connecting to Arduino...")
arduino = serial.Serial(SERIAL_PORT, BAUD_RATE)
time.sleep(2)
print("Connected!")

# ------------------------------
# Real-time prediction loop
# ------------------------------
print("\nStarting live prediction...\n")

while True:
    try:
        line = arduino.readline().decode().strip()

        # Expecting comma-separated values:
        # Flex1,Flex2,Flex3,Flex4,Flex5,AccelX,AccelY,AccelZ,GyroX,GyroY,GyroZ
        parts = line.split(",")

        if len(parts) != 11:
            print("Invalid data:", line)
            continue

        values = np.array(parts, dtype=float).reshape(1, -1)

        # Predict gesture index
        pred = model.predict(values)[0]

        # Convert index → label name
        gesture = label_encoder.inverse_transform([pred])[0]

        print("Recognized Gesture:", gesture)

        # OPTIONAL: Send prediction back to Arduino
        # arduino.write((gesture + "\n").encode())

    except Exception as e:
        print("Error:", e)
