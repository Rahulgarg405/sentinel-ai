import pandas as pd

def process_data():
    df = pd.read_csv("thread_logs.csv")
    features = []

    # Group by run and thread to isolate unique behaviors
    grouped = df.groupby(['run_id', 'thread'])

    for (run_id, thread_name), tdata in grouped:
        resources_held = len(tdata[tdata['event'] == "ACQUIRED"])
        requests = len(tdata[tdata['event'] == "REQUEST"])
        waiting = len(tdata[tdata['event'] == "WAITING"])
        failed = len(tdata[tdata['event'] == "FAILED_FIRST"])
        released = len(tdata[tdata['event'] == "RELEASED"])
        
        # Calculate time span of activity
        ts = tdata['timestamp'].values
        duration = ts[-1] - ts[0] if len(ts) > 1 else 0

        # Label: 1 if the thread encountered a conflict/deadlock scenario, 0 otherwise
        risk = 1 if (waiting > 0 or failed > 0) else 0

        features.append({
            "run_id": run_id,
            "thread": thread_name,
            "held": resources_held,
            "requests": requests,
            "waiting": waiting,
            "failed": failed,
            "released": released,
            "duration": round(duration, 4),
            "risk_label": risk
        })

    dataset = pd.DataFrame(features)
    dataset.to_csv("ml_dataset.csv", index=False)
    print(f"ML Dataset created with {len(dataset)} rows.")
    print(dataset.head())

if __name__ == "__main__":
    process_data()