from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

from ml_app.generate_dataset import generate_dataset
from ml_app.preprocess import preprocess_data


def train_ann():
    df = generate_dataset()
    X = preprocess_data(df)

    # Simulated labels
    y = np.zeros(len(X))
    y[:int(0.2 * len(y))] = 1   # 20% anomalies (simulation)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    model = Sequential([
        Dense(16, activation='relu', input_shape=(X.shape[1],)),
        Dense(8, activation='relu'),
        Dense(1, activation='sigmoid')
    ])

    model.compile(
        optimizer='adam',
        loss='binary_crossentropy',
        metrics=['accuracy']
    )

    model.fit(X_train, y_train, epochs=15, batch_size=8, verbose=1)

    # 🔍 Predictions
    y_pred = (model.predict(X_test) > 0.5).astype(int)

    # 📊 Metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    model.save('ml_app/model/ann_model.h5')

    return accuracy, precision, recall, cm
