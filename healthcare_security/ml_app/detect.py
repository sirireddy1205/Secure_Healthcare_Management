import pandas as pd
from sklearn.ensemble import IsolationForest

def detect_anomaly(df):
    """
    Detect anomalies in access logs using Isolation Forest
    """

    # Safety check
    if df.empty:
        return []

    # Ensure required columns exist
    required_cols = {'user_id', 'action', 'timestamp'}
    if not required_cols.issubset(df.columns):
        return []

    # Convert timestamp to hour
    df['hour'] = pd.to_datetime(df['timestamp']).dt.hour

    # Convert action (string) to numeric code
    action_mapping = {
        'LOGIN': 1,
        'LOGOUT': 2,
        'UPLOAD': 3,
        'DOWNLOAD': 4,
        'PRESCRIPTION': 5,
        'CLINICAL_NOTE': 6
    }

    df['action_code'] = df['action'].map(action_mapping).fillna(0)

    # Feature matrix
    X = df[['user_id', 'action_code', 'hour']]

    # Isolation Forest model
    model = IsolationForest(
        n_estimators=100,
        contamination=0.2,
        random_state=42
    )

    df['anomaly'] = model.fit_predict(X)

    alerts = df[df['anomaly'] == -1]

    # Prepare clean alert output
    return alerts[['user_id', 'action', 'hour']].to_dict(orient='records')
