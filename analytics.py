import pandas as pd

def funding_trends():
    df = pd.read_csv("dataset/startup_funding.csv")
    return df.groupby("Year").sum(numeric_only=True)

def top_companies():
    df = pd.read_csv("dataset/List of companies in India.csv")
    return df.head(10)

def unemployment_trend():
    df = pd.read_csv("dataset/Unemployment in India.csv")
    return df.head(10)