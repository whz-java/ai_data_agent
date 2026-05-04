def analyze_data(df):
    return {
        "total_sales": df["sales"].sum(),
        "avg_sales": df["sales"].mean(),
        "best_day": df.loc[df["sales"].idxmax()]["date"]
    }
