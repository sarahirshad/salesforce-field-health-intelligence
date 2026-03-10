import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def cluster_fields(field_health_df, n_clusters=3):
    """
    Clusters fields into health categories using KMeans
    """

    features = field_health_df[
        [
            "population_rate",
            "freshness_score",
            "entropy_score",
            "volatility_score",
            "field_health_score"
        ]
    ]

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    kmeans = KMeans(
        n_clusters=n_clusters,
        random_state=42,
        n_init=10
    )

    field_health_df["cluster_id"] = kmeans.fit_predict(scaled_features)

    return field_health_df

# def label_clusters(field_health_df):
#     """
#     Assigns business labels to clusters based on average health score
#     """

#     cluster_health = (
#         field_health_df
#         .groupby("cluster_id")["field_health_score"]
#         .mean()
#         .to_dict()
#     )

#     # Sort clusters by health
#     sorted_clusters = sorted(
#         cluster_health,
#         key=cluster_health.get,
#         reverse=True
#     )

#     label_map = {
#         sorted_clusters[0]: "Healthy",
#         sorted_clusters[1]: "Risky",
#         sorted_clusters[2]: "Dead"
#     }

#     field_health_df["health_category"] = (
#         field_health_df["cluster_id"]
#         .map(label_map)
#     )

#     return field_health_df


def label_clusters(field_health_df):
    """
    Assigns business labels to clusters based on average health score
    """

    cluster_health = (
        field_health_df
        .groupby("cluster_id")["field_health_score"]
        .mean()
        .to_dict()
    )

    sorted_clusters = sorted(
        cluster_health,
        key=cluster_health.get,
        reverse=True
    )

    label_map = {
        sorted_clusters[0]: "Healthy",
        sorted_clusters[1]: "Risky",
        sorted_clusters[2]: "Dead"
    }

    field_health_df["cluster_label"] = (
        field_health_df["cluster_id"].map(label_map)
    )

    return field_health_df
