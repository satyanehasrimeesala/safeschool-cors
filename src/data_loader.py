"""Load and validate school and assembly point CSV files."""

from pathlib import Path
from typing import Tuple, List
import pandas as pd

SCHOOL_COLUMNS = [
    "school_id",
    "name",
    "district",
    "state",
    "latitude",
    "longitude",
    "student_count",
    "assembly_point_id",
]

ASSEMBLY_COLUMNS = [
    "assembly_id",
    "name",
    "latitude",
    "longitude",
    "capacity",
]


def validate_dataframe(
    df: pd.DataFrame,
    required_cols: List[str],
    lat_col: str = "latitude",
    lon_col: str = "longitude",
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Validate required columns and coordinate ranges, returning (valid_df, errors_df)."""
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        err = pd.DataFrame([{"row": "All", "issue": f"Missing required columns: {', '.join(missing)}"}])
        return pd.DataFrame(columns=required_cols), err

    errors = []
    valid_mask = pd.Series(True, index=df.index)

    for idx, row in df.iterrows():
        row_issues = []
        for col in required_cols:
            if pd.isna(row[col]) or str(row[col]).strip() == "":
                row_issues.append(f"'{col}' is empty")

        lat = pd.to_numeric(row[lat_col], errors="coerce")
        lon = pd.to_numeric(row[lon_col], errors="coerce")
        if pd.isna(lat) or not (-90 <= lat <= 90):
            row_issues.append("latitude must be a number between -90 and 90")
        if pd.isna(lon) or not (-180 <= lon <= 180):
            row_issues.append("longitude must be a number between -180 and 180")

        if row_issues:
            valid_mask.loc[idx] = False
            errors.append({"row": idx + 1, "issue": "; ".join(row_issues)})

    valid_df = df[valid_mask].copy()
    valid_df[lat_col] = pd.to_numeric(valid_df[lat_col])
    valid_df[lon_col] = pd.to_numeric(valid_df[lon_col])
    errors_df = pd.DataFrame(errors, columns=["row", "issue"])
    return valid_df.reset_index(drop=True), errors_df


def load_schools(path: str | Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load and validate the schools CSV file."""
    df = pd.read_csv(path)
    return validate_dataframe(df, SCHOOL_COLUMNS)


def load_assembly_points(path: str | Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load and validate the assembly points CSV file."""
    df = pd.read_csv(path)
    return validate_dataframe(df, ASSEMBLY_COLUMNS)
