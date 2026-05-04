def clean_data(df):
    df = df.dropna()
    df["sales_per_user"] = df["sales"] / df["users"]
    return df
