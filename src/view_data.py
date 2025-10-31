import pandas as pd

df = pd.read_csv("data/traffic_simulated.csv")
print(df.head())
print("\nNumber of rows:", len(df))
