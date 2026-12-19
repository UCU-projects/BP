from pathlib import Path
import webbrowser
import folium
import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd

PALETTE = [
    "#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4", "#42d4f4",
    "#f032e6", "#9a6324", "#469990", "#800000", "#808000", "#000075",
]


def resolve_paths() -> tuple[Path, Path]:
    base = Path("202610-citibike-tripdata") if Path("202610-citibike-tripdata").is_dir() else Path(".")
    return base / "database.csv", base / "pii_lookup_key.csv"


def infer_homes(df: pd.DataFrame) -> pd.DataFrame:
    """Score stations per user using morning departures and evening returns."""
    dep = df[["user_id", "departure_id", "hour"]].rename(columns={"departure_id": "station_id"})
    dep["score"] = np.where(dep["hour"].between(5, 10), 3.0, 1.0)

    ret = df[["user_id", "return_id", "hour"]].rename(columns={"return_id": "station_id"})
    ret["score"] = np.where(ret["hour"].between(18, 23) | ret["hour"].between(0, 1), 3.0, 1.0)

    events = pd.concat([dep[["user_id", "station_id", "score"]], ret[["user_id", "station_id", "score"]]])
    trip_counts = df.groupby("user_id").size().rename("trips_in_slice")

    scores = events.groupby(["user_id", "station_id"])["score"].sum().reset_index()
    best = (
        scores.sort_values("score", ascending=False)
        .drop_duplicates("user_id")
        .set_index("user_id")
        .rename(columns={"station_id": "inferred_home_id", "score": "top_score"})
    )
    return best.join(trip_counts)


def build_nyc_hulls(df: pd.DataFrame) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Replicate workshop.py Louvain clustering calibrated for NYC (EPSG:32618)."""
    clean = df[df["departure_id"] != df["return_id"]].copy()
    G = nx.Graph()

    dep = clean[["departure_id", "departure_name", "departure_latitude", "departure_longitude"]]
    ret = clean[["return_id", "return_name", "return_latitude", "return_longitude"]]
    dep.columns = ret.columns = ["id", "name", "lat", "lon"]
    stations = pd.concat([dep, ret]).drop_duplicates("id").set_index("id")

    for sid, row in stations.iterrows():
        G.add_node(sid, name=row["name"], lat=row["lat"], lon=row["lon"])

    a = clean[["departure_id", "return_id"]].min(axis=1)
    b = clean[["departure_id", "return_id"]].max(axis=1)
    counts = pd.DataFrame({"a": a, "b": b}).value_counts()
    G.add_weighted_edges_from((u, v, int(w)) for (u, v), w in counts.items())

    communities = nx.community.louvain_communities(G, weight="weight", resolution=2, seed=42)
    clusters = sorted((c for c in communities if len(c) >= 3), key=len, reverse=True)

    rows = [
        {"station_id": sid, "cluster": i, **G.nodes[sid]}
        for i, cluster in enumerate(clusters)
        for sid in cluster
    ]
    st_gdf = gpd.GeoDataFrame(
        rows,
        geometry=gpd.points_from_xy([r["lon"] for r in rows], [r["lat"] for r in rows]),
        crs="EPSG:4326",
    )
    hulls = st_gdf.dissolve(by="cluster").convex_hull.to_frame("geometry")
    hulls = gpd.GeoDataFrame(hulls, geometry="geometry", crs="EPSG:4326")
    hulls["stations"] = st_gdf.groupby("cluster").size()
    hulls["area_km2"] = (hulls.to_crs("EPSG:32618").area / 1e6).round(2)
    return st_gdf, hulls.reset_index()


def render_home_audit_map(
    stations_df: pd.DataFrame,
    hulls: gpd.GeoDataFrame,
    eval_df: pd.DataFrame,
    out_html: str = "home_inference_map.html",
    sample_users: int = 150,
    open_browser: bool = True,
) -> None:
    m = folium.Map(
        location=[40.75, -73.98],
        zoom_start=12,
        tiles=r"https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png",
        attr="&copy; OpenStreetMap contributors, tiles &copy; OpenStreetMap France",
    )

    hull_layer = folium.FeatureGroup(name="Neighborhood Clusters (Louvain)")
    for _, h in hulls.iterrows():
        color = PALETTE[h["cluster"] % len(PALETTE)]
        folium.GeoJson(
            h["geometry"],
            style_function=lambda _, c=color: {"color": c, "fillColor": c, "weight": 1.5, "fillOpacity": 0.12},
            tooltip=f"Cluster {h['cluster']}: {h['stations']} stations ({h['area_km2']} km²)",
        ).add_to(hull_layer)
    hull_layer.add_to(m)

    audit_layer = folium.FeatureGroup(name="Home Inference Audit (Sample Users)")
    st_lookup = stations_df.set_index("station_id")[["name", "lat", "lon"]]

    active = eval_df[eval_df["trips_in_slice"] >= 4].head(sample_users)
    for uid, row in active.iterrows():
        pred_id = row["inferred_home_id"]
        true_id = row["true_home_station_id"]
        if pred_id not in st_lookup.index or true_id not in st_lookup.index:
            continue

        pred_st = st_lookup.loc[pred_id]
        true_st = st_lookup.loc[true_id]
        is_hit = pred_id == true_id

        jitter_lat = np.random.default_rng(abs(hash(uid)) % 10**6).normal(0, 0.00025)
        jitter_lon = np.random.default_rng(abs(hash(uid + "_x")) % 10**6).normal(0, 0.00025)

        folium.CircleMarker(
            location=[pred_st["lat"] + jitter_lat, pred_st["lon"] + jitter_lon],
            radius=5,
            color="#1b9e77" if is_hit else "#d95f02",
            fill=True,
            fill_opacity=0.85,
            tooltip=(
                f"<b>{uid}</b> ({row['trips_in_slice']} weekday trips)<br>"
                f"Inferred Home: {pred_st['name']}<br>"
                f"True Home: {true_st['name']}<br>"
                f"Status: {'MATCH' if is_hit else 'MISMATCH'}"
            ),
        ).add_to(audit_layer)

        if not is_hit:
            folium.PolyLine(
                locations=[[pred_st["lat"], pred_st["lon"]], [true_st["lat"], true_st["lon"]]],
                color="#d95f02",
                weight=1.5,
                dash_array="4, 4",
                opacity=0.7,
            ).add_to(audit_layer)

    audit_layer.add_to(m)
    folium.LayerControl().add_to(m)

    out_path = Path(out_html).resolve()
    m.save(str(out_path))
    print(f"\nSaved interactive audit map -> {out_path}")

    if open_browser:
        webbrowser.open(out_path.as_uri())


if __name__ == "__main__":
    db_path, key_path = resolve_paths()
    df = pd.read_csv(db_path)
    truth = pd.read_csv(key_path).set_index("user_id")

    dt = pd.to_datetime(df["departure"], errors="coerce")
    df["is_weekday"] = dt.dt.weekday < 5
    df["hour"] = dt.dt.hour

    print("=== 1. DATE FILTER COMPARISON ===")
    slices = {
        "All Days (Mon-Sun)": df,
        "Weekdays Only (Mon-Fri)": df[df["is_weekday"]],
        "Weekends Only (Sat-Sun)": df[~df["is_weekday"]],
    }
    weekday_eval = None
    for label, sub in slices.items():
        res = infer_homes(sub).join(truth[["true_home_station_id"]], how="inner")
        acc = (res["inferred_home_id"] == res["true_home_station_id"]).mean() * 100
        print(f"{label:<26} | Users: {len(res):>5,} | Home Inference Accuracy: {acc:>5.1f}%")
        if "Weekdays" in label:
            weekday_eval = res

    print("\n=== 2. ACCURACY BY OBSERVED WEEKDAY TRIPS (DATA RETENTION RISK) ===")
    weekday_sorted = df[df["is_weekday"]].sort_values("departure")

    for k in [1, 2, 3, 5, 10, 20]:
        truncated = weekday_sorted.groupby("user_id", sort=False).head(k)
        res = infer_homes(truncated).join(truth[["true_home_station_id"]], how="inner")
        if len(res) == 0:
            print(f"First {k:>2} trips | Users:     0 | Home Inference Accuracy:   N/A")
        else:
            acc = (res["inferred_home_id"] == res["true_home_station_id"]).mean() * 100
            print(f"First {k:>2} trips | Users: {len(res):>5,} | Home Inference Accuracy: {acc:>5.1f}%")

    stations_gdf, hulls_gdf = build_nyc_hulls(df)
    render_home_audit_map(stations_gdf, hulls_gdf, weekday_eval)