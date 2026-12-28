
import ast
import pandas as pd

REPORT_PATH = "reports/recommendation_diagnostics.csv"

def parse_recommendations(value):
    if pd.isna(value) or not str(value).strip():
        return []

    try:
        result = ast.literal_eval(value)
        return result if isinstance(result, list) else []
    except (ValueError, SyntaxError):
        return []


def main():
    data = pd.read_csv(REPORT_PATH)

    print("\nRECOMMENDATION AVAILABILITY ANALYSIS")
    print("=" * 70)
    print(f"Evaluation customers: {len(data)}")

    columns = {
        "Popularity": "Popularity_recommendations",
        "User-based CF": "User-based CF_recommendations",
        "Item-item CF": "Item-item CF_recommendations",
        "Hybrid": "Hybrid_recommendations",
    }

    summary = []

    for model, column in columns.items():
        counts = data[column].apply(
            lambda value: len(parse_recommendations(value))
        )

        summary.append({
            "Model": model,
            "Customers with recommendations": int((counts > 0).sum()),
            "Customers with 10 recommendations": int((counts >= 10).sum()),
            "Average recommendations": round(counts.mean(), 3),
            "Maximum recommendations": int(counts.max()),
        })

    result = pd.DataFrame(summary)
    print("\n")
    print(result.to_string(index=False))

    print("\nANALYSIS COMPLETED")


if __name__ == "__main__":
    main()
