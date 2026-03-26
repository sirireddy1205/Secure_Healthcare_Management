import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

def preprocess_data(df):
    le_action = LabelEncoder()
    le_ip = LabelEncoder()

    df['action'] = le_action.fit_transform(df['action'])
    df['ip'] = le_ip.fit_transform(df['ip'])

    X = df[['user_id', 'action', 'ip', 'hour']]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    return X_scaled
