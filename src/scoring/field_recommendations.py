def generate_field_recommendation(row):
    """
    Generates actionable recommendation per field
    """

    if (
        row["health_category"] == "Dead"
        and row["population_rate"] < 0.4
        and row["freshness_score"] < 20
    ):
        return "Safe to deprecate"

    if (
        row["health_category"] == "Healthy"
        and row["freshness_score"] > 60
    ):
        return "Keep as-is"

    if (
        row["health_category"] == "Risky"
        and row["freshness_score"] < 40
    ):
        return "Review business relevance"

    if row["volatility_score"] > 70:
        return "Add validation or user training"

    if (
        row["population_rate"] > 0.7
        and row["entropy_score"] < 30
    ):
        return "Standardize values (picklist / rules)"

    return "Monitor"
