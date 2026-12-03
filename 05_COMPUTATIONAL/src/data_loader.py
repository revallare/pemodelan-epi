"""
Read-only data loader for Stage 5 Computational Implementation.

Loads strictly from approved Stage 2 processed CSVs and Stage 4 verified
parameters without modifying any files in 00_SOURCE_DATA/.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC_DIR = ROOT / "02_DATA_AUDIT" / "processed_data"
MATH_JSON = ROOT / "04_MATHEMATICAL_MODEL" / "math_verification_summary.json"


@dataclass(frozen=True)
class IndonesiaMeaslesData:
    """Container for audited calibration (2017-2021) and scenario (2022-2026) inputs."""

    months_idx: np.ndarray            # 1..60
    year_month: list[str]             # ["2017-01", ..., "2021-12"]
    observed_cases: np.ndarray        # integer suspected cases length 60
    pop_years: np.ndarray             # 2017..2026
    pop_mid_month_t: np.ndarray       # mid-year time coordinates [6, 18, ..., 114]
    pop_persons: np.ndarray           # BPS national population length 10
    wuenic_mcv1: dict[int, float]     # year -> proportion in [0, 1] (2014..2025)
    wuenic_mcv2: dict[int, float]     # year -> proportion in [0, 1] (2014..2025)
    kemkes_mcv1: dict[int, float]     # year -> proportion in [0, 1] (2017..2021, sensitivity ref)
    kemkes_mcv2: dict[int, float]     # year -> proportion in [0, 1] (2017..2021, sensitivity ref)
    anchored: dict                    # exact constants from Stage 4 verification

    def population_at(self, t: float | np.ndarray) -> float | np.ndarray:
        """Continuous linear interpolation of BPS mid-year national population.

        t=0 corresponds to 2017-01-01; mid-year 2017 is t=6.0 (N = 261,890,900),
        so np.interp clamps t <= 6.0 to N_2017 exactly matching Stage 4 N(0).
        """
        return np.interp(t, self.pop_mid_month_t, self.pop_persons)

    def coverage_at_year(self, year: int, override: tuple[float, float] | None = None) -> tuple[float, float]:
        """Return (MCV1, MCV2) proportions for a given calendar year.

        For years >= 2026 (where WUENIC ends at 2025), uses 2025 values unless overridden.
        """
        if override is not None:
            return override
        y_clamped = min(max(int(year), 2014), 2025)
        return self.wuenic_mcv1[y_clamped], self.wuenic_mcv2[y_clamped]

    def coverage_at_t(self, t: float, scenario_2026_onward: tuple[float, float] | None = None) -> tuple[float, float]:
        """Stepwise annual WUENIC routine coverage at month t >= 0 (t=0 -> Jan 2017)."""
        year = 2017 + int(np.floor(max(t, 0.0) / 12.0))
        if scenario_2026_onward is not None and year >= 2026:
            return scenario_2026_onward
        return self.coverage_at_year(year)


def load_indonesia_measles_data() -> IndonesiaMeaslesData:
    """Load approved processed datasets and verified Stage 4 anchors."""
    cases_df = pd.read_csv(PROC_DIR / "measles_national_monthly_2017_2021.csv").sort_values(["year", "month"])
    if len(cases_df) != 60 or cases_df["suspected_measles_cases"].isna().any():
        raise ValueError("Expected 60 complete monthly observations in measles_national_monthly_2017_2021.csv")

    pop_df = pd.read_csv(PROC_DIR / "population_provincial_2017_2026.csv")
    pop_id = pop_df[pop_df["province_standard"] == "Indonesia"].sort_values("year")

    wuenic_df = pd.read_csv(PROC_DIR / "wuenic_indonesia_mcv_2014_2025.csv")
    mcv1_map = {
        int(row.year): float(row.wuenic_estimate_pct) / 100.0
        for row in wuenic_df[wuenic_df["antigen"] == "MCV1"].itertuples()
    }
    mcv2_map = {
        int(row.year): float(row.wuenic_estimate_pct) / 100.0
        for row in wuenic_df[wuenic_df["antigen"] == "MCV2"].itertuples()
    }

    kem_df = pd.read_csv(PROC_DIR / "kemenkes_immunization_province_2017_2021.csv")
    kem_id = kem_df[kem_df["province_standard"] == "Indonesia"].sort_values("year")
    kem1_map = {int(r.year): float(r.mcv1_coverage_pct) / 100.0 for r in kem_id.itertuples()}
    kem2_map = {int(r.year): float(r.mcv2_coverage_pct) / 100.0 for r in kem_id.itertuples()}

    anchored = json.loads(MATH_JSON.read_text(encoding="utf-8"))["anchored_parameters"]

    pop_years = pop_id["year"].to_numpy(dtype=int)
    pop_mid_t = (pop_years - 2017) * 12.0 + 6.0
    pop_persons = pop_id["population_persons_derived"].to_numpy(dtype=float)

    return IndonesiaMeaslesData(
        months_idx=np.arange(1, 61, dtype=int),
        year_month=cases_df["year_month"].tolist(),
        observed_cases=cases_df["suspected_measles_cases"].to_numpy(dtype=int),
        pop_years=pop_years,
        pop_mid_month_t=pop_mid_t,
        pop_persons=pop_persons,
        wuenic_mcv1=mcv1_map,
        wuenic_mcv2=mcv2_map,
        kemkes_mcv1=kem1_map,
        kemkes_mcv2=kem2_map,
        anchored=anchored,
    )
