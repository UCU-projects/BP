'''
fakizing data
'''

from pathlib import Path
import numpy as np
import pandas as pd

FIRST_NAMES = [
    "Liam", "Emma", "Noah", "Olivia", "Ava", "Sophia", "Lucas", "Mia",
    "Ethan", "Isabella", "Mason", "Amelia", "Logan", "Harper", "James",
    "Evelyn", "Benjamin", "Abigail", "Jacob", "Emily", "Michael", "Ella",
    "Daniel", "Elizabeth", "Henry", "Camila", "Jackson", "Luna", "Sebastian", "Sofia",
    "Mateo", "Avery", "Jack", "Mila", "Owen", "Aria", "Theodore", "Scarlett",
    "Aiden", "Penelope", "Samuel", "Layla", "Joseph", "Chloe", "John", "Victoria",
    "David", "Madison", "Wyatt", "Eleanor", "Julian", "Grace", "Leo", "Nora",
    "Gabriel", "Hazel", "Zoe", "Isaac", "Stella", "Anthony", "Aurora",
    "Dylan", "Natalie", "Ezra", "Emilia", "Thomas", "Everly", "Charles", "Leah",
    "Christopher", "Aubrey", "Jaxon", "Willow", "Maverick", "Addison", "Josiah", "Lucy",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
    "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
    "Carter", "Roberts", "Patel", "Kim", "Chen", "Singh", "Kowalski", "Novak",
    "Phillips", "Evans", "Turner", "Diaz", "Parker", "Cruz", "Edwards", "Collins",
    "Reyes", "Stewart", "Morris", "Morales", "Murphy", "Cook", "Rogers", "Gutierrez",
    "Ortiz", "Morgan", "Cooper", "Peterson", "Bailey", "Reed", "Kelly", "Howard",
]


def simulate_raw_pii(df: pd.DataFrame, num_users: int = 5000, seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Attach realistic (first_name, last_name) riders with weekday commute & weekend leisure patterns."""
    rng = np.random.default_rng(seed)

    all_pairs = sorted({(f, l) for f in FIRST_NAMES for l in LAST_NAMES})
    chosen_idx = rng.choice(len(all_pairs), size=min(num_users, len(all_pairs)), replace=False)
    personas = pd.DataFrame([all_pairs[i] for i in chosen_idx], columns=["first_name", "last_name"])

    stations_pool = df["start_station_id"].values
    personas["true_home_raw_id"] = rng.choice(stations_pool, size=len(personas), replace=True)
    personas["true_work_raw_id"] = rng.choice(stations_pool, size=len(personas), replace=True)

    home_groups = personas.groupby("true_home_raw_id").indices
    work_groups = personas.groupby("true_work_raw_id").indices

    if "started_at" in df.columns:
        dt = pd.to_datetime(df["started_at"], errors="coerce")
        is_weekday = dt.dt.weekday < 5
        hour = dt.dt.hour
        period = np.where(
            ~is_weekday, "weekend_leisure",
            np.where(hour.between(5, 10), "weekday_morning",
            np.where(hour.between(16, 20), "weekday_evening", "weekday_midday"))
        )
    else:
        period = np.full(len(df), "weekday_morning")

    assigned_persona = np.empty(len(df), dtype=int)
    all_rider_indices = np.arange(len(personas))
    temp = pd.DataFrame({"station": df["start_station_id"].values, "period": period})

    for (station_id, p_type), row_positions in temp.groupby(["station", "period"]).groups.items():
        pos = np.asarray(row_positions)

        if p_type == "weekday_morning":
            candidates, local_prob = home_groups.get(station_id), 0.85
        elif p_type == "weekday_evening":
            candidates, local_prob = work_groups.get(station_id), 0.80
        elif p_type == "weekend_leisure":
            candidates, local_prob = home_groups.get(station_id), 0.20
        else:
            h = home_groups.get(station_id, np.array([], dtype=int))
            w = work_groups.get(station_id, np.array([], dtype=int))
            candidates, local_prob = np.unique(np.concatenate([h, w])), 0.50

        if candidates is not None and len(candidates) > 0:
            is_local = rng.random(len(pos)) < local_prob
            assigned_persona[pos[is_local]] = rng.choice(candidates, size=is_local.sum())
            assigned_persona[pos[~is_local]] = rng.choice(all_rider_indices, size=(~is_local).sum())
        else:
            assigned_persona[pos] = rng.choice(all_rider_indices, size=len(pos))

    df = df.copy()
    df["first_name"] = personas["first_name"].values[assigned_persona]
    df["last_name"] = personas["last_name"].values[assigned_persona]
    return df, personas


def anonymize_users(
    df: pd.DataFrame,
    personas: pd.DataFrame,
    id_lookup: dict[str, int],
    save_key_path: Path,
) -> pd.DataFrame:
    """Replace (first_name, last_name) with sequential pseudonyms: user1, user2, ..."""
    df = df.copy()
    unique_people = (
        df[["first_name", "last_name"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    unique_people["user_id"] = [f"user{i + 1}" for i in range(len(unique_people))]

    lookup_key = unique_people.merge(personas, on=["first_name", "last_name"], how="left")
    lookup_key["true_home_station_id"] = lookup_key["true_home_raw_id"].map(id_lookup)
    lookup_key["true_work_station_id"] = lookup_key["true_work_raw_id"].map(id_lookup)
    lookup_key.drop(columns=["true_home_raw_id", "true_work_raw_id"]).to_csv(save_key_path, index=False)

    df = df.merge(unique_people, on=["first_name", "last_name"], how="left")
    return df.drop(columns=["first_name", "last_name"])


def build_all_parts(
    pattern: str = "202610-citibike-tripdata-part*.csv",
    nrows_per_part: int | None = None,
    num_users: int = 5000,
    save_individual_parts: bool = True,
) -> None:
    search_dir = Path("202610-citibike-tripdata") if Path("202610-citibike-tripdata").is_dir() else Path(".")
    part_files = sorted(
        p for p in search_dir.glob(pattern)
        if not p.stem.endswith("a")
    )

    if not part_files:
        raise FileNotFoundError(f"No matching CSV files found in {search_dir.resolve()}")

    rename_map = {
        "start station id": "start_station_id",
        "start station name": "start_station_name",
        "end station id": "end_station_id",
        "end station name": "end_station_name",
        "start station latitude": "start_lat",
        "start station longitude": "start_lng",
        "end station latitude": "end_lat",
        "end station longitude": "end_lng",
        "usertype": "user_type",
        "member_casual": "user_type",
        "starttime": "started_at",
        "stoptime": "ended_at",
    }

    frames = []
    for path in part_files:
        print(f"Loading {path.name}...")
        part_df = pd.read_csv(path, nrows=nrows_per_part, low_memory=False).rename(columns=rename_map)
        part_df = part_df.dropna(
            subset=["start_station_id", "end_station_id", "start_lat", "start_lng", "end_lat", "end_lng"]
        )
        part_df["start_station_id"] = part_df["start_station_id"].astype(str).str.strip()
        part_df["end_station_id"] = part_df["end_station_id"].astype(str).str.strip()
        part_df["_source_stem"] = path.stem
        frames.append(part_df)

    df = pd.concat(frames, ignore_index=True)
    print(f"Total valid trips across {len(part_files)} parts: {len(df):,}")

    # Deduplicate station IDs before union so lookup keys are strictly unique
    all_ids = pd.Index(df["start_station_id"].unique()).union(pd.Index(df["end_station_id"].unique()))
    id_lookup = dict(zip(all_ids, range(1, len(all_ids) + 1)))

    # 1. Simulate time-aware raw PII across all parts
    df_with_pii, personas = simulate_raw_pii(df, num_users=num_users)

    # 2. Anonymize into user1..userN and save ground-truth lookup key
    key_path = search_dir / "pii_lookup_key.csv"
    df_anon = anonymize_users(df_with_pii, personas, id_lookup, save_key_path=key_path)

    # 3. Compute Haversine distance in meters
    lat1, lon1 = np.radians(df_anon["start_lat"]), np.radians(df_anon["start_lng"])
    lat2, lon2 = np.radians(df_anon["end_lat"]), np.radians(df_anon["end_lng"])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    dist_m = (2 * 6_371_000 * np.arcsin(np.sqrt(a))).round().astype(int)

    out = pd.DataFrame({
        "departure_id": df_anon["start_station_id"].map(id_lookup),
        "departure_name": df_anon["start_station_name"],
        "return_id": df_anon["end_station_id"].map(id_lookup),
        "return_name": df_anon["end_station_name"],
        "distance (m)": dist_m,
        "departure_latitude": df_anon["start_lat"],
        "departure_longitude": df_anon["start_lng"],
        "return_latitude": df_anon["end_lat"],
        "return_longitude": df_anon["end_lng"],
        "user_id": df_anon["user_id"],
    })
    if "user_type" in df_anon.columns:
        out["user_type"] = df_anon["user_type"]
    if "rideable_type" in df_anon.columns:
        out["rideable_type"] = df_anon["rideable_type"]
    if "started_at" in df_anon.columns:
        out["departure"] = df_anon["started_at"]
    if "ended_at" in df_anon.columns:
        out["return_time"] = df_anon["ended_at"]

    combined_path = search_dir / "database.csv"
    out.to_csv(combined_path, index=False)
    print(f"Saved combined dataset ({len(out):,} rows, {out['user_id'].nunique():,} users) -> {combined_path}")

    if save_individual_parts:
        for stem, group_idx in df_anon.groupby("_source_stem").groups.items():
            part_out_path = search_dir / f"{stem}a.csv"
            out.iloc[group_idx].to_csv(part_out_path, index=False)
            print(f"Saved {len(group_idx):,} rows -> {part_out_path}")


if __name__ == "__main__":
    build_all_parts(nrows_per_part=None, num_users=5000, save_individual_parts=False)