from __future__ import annotations

from pathlib import Path
from typing import Union

import pandas as pd


class DataLoader:
    """Load the tabular formats used by CATI/CAPI projects."""

    SUPPORTED = {".csv", ".tsv", ".xlsx", ".xls", ".sav", ".parquet"}

    # ── Sheet introspection ────────────────────────────────────────────────────

    @staticmethod
    def get_sheets(path: Union[str, Path]) -> list[str]:
        """Return sheet names for Excel files, or ['Sheet1'] for other formats."""
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        if suffix in {".xlsx", ".xls"}:
            try:
                return pd.ExcelFile(file_path).sheet_names
            except Exception:
                return ["Sheet1"]
        return ["Sheet1"]

    # ── Load ───────────────────────────────────────────────────────────────────

    def load(self, path: Union[str, Path], sheet_name: Union[int, str] = 0) -> pd.DataFrame:
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        if suffix not in self.SUPPORTED:
            raise ValueError(f"Unsupported dataset format: {suffix or 'unknown'}")
        if suffix == ".csv":
            return pd.read_csv(file_path, low_memory=False)
        if suffix == ".tsv":
            return pd.read_csv(file_path, sep="\t", low_memory=False)
        if suffix in {".xlsx", ".xls"}:
            return pd.read_excel(file_path, sheet_name=sheet_name)
        if suffix == ".parquet":
            return pd.read_parquet(file_path)
        # .sav — SPSS format
        try:
            import pyreadstat
        except ImportError as exc:
            raise RuntimeError(
                "SPSS .sav support requires pyreadstat: pip install pyreadstat"
            ) from exc
        frame, meta = pyreadstat.read_sav(str(file_path), apply_value_formats=True)
        # Rename columns to their variable labels where available
        if meta.column_labels:
            rename = {
                col: label
                for col, label in zip(meta.column_names, meta.column_labels)
                if label and label.strip()
            }
            if rename:
                frame = frame.rename(columns=rename)
        return frame
