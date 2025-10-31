import pandas as pd
import numpy as np

areas = ["Downtown", "Suburb", "Industrial", "Residential"]
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

data = []
for area in areas:
    for day in days:
        for hour in range(0, 24):
            avg_speed = np.random.uniform(20, 70)
            traffic_density = np.random.uniform(20, 100)
            is_peak_hour = 1 if hour in [8, 9, 17, 18] else 0
            congestion = (traffic_density * 0.6) + (is_peak_hour * 20) - (avg_speed * 0.3)
            data.append([area, day, hour, avg_speed, traffic_density, is_peak_hour, congestion])

df = pd.DataFrame(data, columns=["area", "day", "hour", "avg_speed", "traffic_density", "is_peak_hour", "congestion_level"])
df.to_csv("data/traffic_simulated.csv", index=False)

print("✅ Dataset created at data/traffic_simulated.csv")
