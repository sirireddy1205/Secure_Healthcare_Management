import pandas as pd
from storage_app.models import AccessLog

def generate_dataset():
    logs = AccessLog.objects.all()

    data = []

    for log in logs:
        data.append([
            log.user.id,
            log.action,
            log.ip_address,
            log.timestamp.hour
        ])

    df = pd.DataFrame(data, columns=[
        'user_id', 'action', 'ip', 'hour'
    ])

    return df
