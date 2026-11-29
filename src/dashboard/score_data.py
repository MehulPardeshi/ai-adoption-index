"""Validated readers for consensus company scores and the sector index."""

import csv
from dataclasses import dataclass
from io import StringIO
import math
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from src.nlp.taxonomy_v0 import ALL_SCENARIOS


SCORES_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "sec"
    / "company_scores_consensus.csv"
)

FINAL_DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "sec"
    / "sp500_financials"
)
REVIEWED_SCORES_FILE = FINAL_DATA_DIR / "agent_scores_reviewed.csv"
SECTOR_FIRM_SCORES_FILE = FINAL_DATA_DIR / "sector_index_firms.csv"
FINAL_SECTOR_INDEX_FILE = FINAL_DATA_DIR / "sector_index.csv"
FINAL_FIRMS_FILE = FINAL_DATA_DIR / "firms.csv"

SECTOR_INDEX_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "sec"
    / "sector_index.csv"
)

SCORE_COLUMNS = (
    "company",
    "ticker",
    "fiscal_year",
    "ai_use_score",
    "scenarios_with_use",
    "readiness_score",
    "talk_ratio_pct",
    "substantive_ai_passages",
)

SECTOR_INDEX_COLUMNS = (
    "fiscal_year",
    "n_firms",
    "ai_ew",
    "ai_cw",
    "total_public_float_usd",
    "firms",
)

FIRM_LABELS = {
    "JPM": "JPMorgan Chase",
    "BAC": "Bank of America",
    "COF": "Capital One",
    "WFC": "Wells Fargo",
    "C": "Citigroup",
    "SCHW": "Charles Schwab",
    "PFG": "Principal Financial Group",
}

SECTOR_FIRM_TICKERS = frozenset({"JPM", "BAC", "COF", "WFC", "SCHW", "PFG"})

PARTIAL_FISCAL_YEARS = frozenset({2026})

SCORE_METRIC_HELP = {
    "AI Use Score": (
        "A 0–100 disclosure score: for each use-case scenario, strongest "
        "specific deployed (D2), general deployed (D1), or planned (P) evidence is weighted "
        "3, 1, or 0.5; enterprise-wide (ENT) evidence can count once. The total is scaled "
        "by 33 and capped at 100. It measures scored disclosures, not verified firm-wide adoption. "
        "The 76-firm score file uses agent labels, with all held passages reviewed by people."
    ),
    "Readiness Score": (
        "A 0–100 disclosure score for AI governance, talent, and investment "
        "enablers, using the same 3/1/0.5 weights for D2, D1, and P evidence and scaling "
        "the total by 9. "
        "It is not a comprehensive assessment of organizational readiness. The 76-firm "
        "score file uses agent labels, with all held passages reviewed by people."
    ),
    "Talk Ratio (%)": (
        "The percentage of substantive AI passages labeled N (no evidence of the firm's own "
        "AI use, such as risk or regulation discussion) among all substantive AI passages "
        "(all labels except X, which is not substantive). A higher value means more passages "
        "lack evidence of the firm's own use; it does not measure total AI discussion volume."
    ),
}


@dataclass(frozen=True)
class CompanyYearScore:
    company: str
    ticker: str
    fiscal_year: int
    ai_use_score: int
    scenarios_with_use: tuple[str, ...]
    readiness_score: int | None
    talk_ratio_pct: int | None
    substantive_ai_passages: int | None


@dataclass(frozen=True)
class SectorYearIndex:
    fiscal_year: int
    n_firms: int
    ai_ew: float
    ai_cw: float
    total_public_float_usd: int
    firms: tuple[str, ...]


def company_scores_csv(scores: Sequence[CompanyYearScore]) -> bytes:
    """Serialize company scores using the source CSV schema."""
    rows = (
        {
            "company": score.company,
            "ticker": score.ticker,
            "fiscal_year": score.fiscal_year,
            "ai_use_score": score.ai_use_score,
            "scenarios_with_use": " ".join(score.scenarios_with_use),
            "readiness_score": score.readiness_score,
            "talk_ratio_pct": score.talk_ratio_pct,
            "substantive_ai_passages": score.substantive_ai_passages,
        }
        for score in scores
    )
    return _csv_bytes(SCORE_COLUMNS, rows)


def sector_index_csv(rows: Sequence[SectorYearIndex]) -> bytes:
    """Serialize sector-index rows using the source CSV schema."""
    export_rows = (
        {
            "fiscal_year": row.fiscal_year,
            "n_firms": row.n_firms,
            "ai_ew": row.ai_ew,
            "ai_cw": row.ai_cw,
            "total_public_float_usd": row.total_public_float_usd,
            "firms": " ".join(row.firms),
        }
        for row in rows
    )
    return _csv_bytes(SECTOR_INDEX_COLUMNS, export_rows)


def _csv_bytes(
    columns: Sequence[str],
    rows: Iterable[dict[str, object]],
) -> bytes:
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def _required_text(row: Mapping[str, str | None], column: str, line: int) -> str:
    value = row.get(column)
    if value is None or not value.strip():
        raise ValueError(f"line {line}: {column} must not be blank")
    return value.strip()


def _integer(
    row: Mapping[str, str | None],
    column: str,
    line: int,
    *,
    minimum: int,
    maximum: int | None = None,
) -> int:
    value = row.get(column)
    if value is None or not value.strip():
        raise ValueError(f"line {line}: {column} must not be blank")
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError(f"line {line}: {column} must be an integer") from exc
    if parsed < minimum or (maximum is not None and parsed > maximum):
        bounds = f"{minimum} or greater"
        if maximum is not None:
            bounds = f"between {minimum} and {maximum}"
        raise ValueError(f"line {line}: {column} must be {bounds}")
    return parsed


def _float(
    row: Mapping[str, str | None],
    column: str,
    line: int,
    *,
    minimum: float,
    maximum: float | None = None,
) -> float:
    value = row.get(column)
    if value is None or not value.strip():
        raise ValueError(f"line {line}: {column} must not be blank")
    try:
        parsed = float(value)
    except ValueError as exc:
        raise ValueError(f"line {line}: {column} must be a number") from exc
    if not math.isfinite(parsed):
        raise ValueError(f"line {line}: {column} must be finite")
    if parsed < minimum or (maximum is not None and parsed > maximum):
        bounds = f"{minimum} or greater"
        if maximum is not None:
            bounds = f"between {minimum} and {maximum}"
        raise ValueError(f"line {line}: {column} must be {bounds}")
    return parsed


def _optional_integer(
    row: Mapping[str, str | None],
    column: str,
    line: int,
    *,
    minimum: int,
    maximum: int | None = None,
) -> int | None:
    value = row.get(column)
    if value is None or not value.strip():
        return None
    return _integer(
        row,
        column,
        line,
        minimum=minimum,
        maximum=maximum,
    )


def complete_fiscal_year_scores(
    scores: Sequence[CompanyYearScore],
) -> tuple[CompanyYearScore, ...]:
    """Keep only score rows for fiscal years known to be complete in this pilot."""
    return tuple(
        score for score in scores if score.fiscal_year not in PARTIAL_FISCAL_YEARS
    )


def complete_sector_index_years(
    rows: Sequence[SectorYearIndex],
) -> tuple[SectorYearIndex, ...]:
    """Keep only sector index rows for fiscal years known to be complete."""
    return tuple(
        row for row in rows if row.fiscal_year not in PARTIAL_FISCAL_YEARS
    )


def format_scenario_code(code: str) -> str:
    """Return a scenario code with its frozen codebook label."""
    try:
        description = ALL_SCENARIOS[code]
    except KeyError as exc:
        raise ValueError(f"unknown taxonomy scenario code {code!r}") from exc
    return f"{code} — {description}"


def load_company_scores(path: Path = SCORES_FILE) -> tuple[CompanyYearScore, ...]:
    """Load consensus annual scores; never fills missing company-years with zero."""
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError("score CSV is missing its header row")
        missing_columns = set(SCORE_COLUMNS) - set(reader.fieldnames)
        if missing_columns:
            raise ValueError(
                f"score CSV is missing required columns: {', '.join(sorted(missing_columns))}"
            )

        scores = []
        seen_keys = set()
        for line, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"line {line}: row contains more values than the header")

            company = _required_text(row, "company", line)
            ticker = _required_text(row, "ticker", line)
            fiscal_year = _integer(row, "fiscal_year", line, minimum=1900)
            ai_use_score = _integer(row, "ai_use_score", line, minimum=0, maximum=100)
            readiness_score = _integer(
                row, "readiness_score", line, minimum=0, maximum=100
            )
            talk_ratio_pct = _optional_integer(
                row,
                "talk_ratio_pct",
                line,
                minimum=0,
                maximum=100,
            )
            substantive_ai_passages = _integer(
                row, "substantive_ai_passages", line, minimum=0
            )
            key = (ticker, fiscal_year)
            if key in seen_keys:
                raise ValueError(
                    f"line {line}: duplicate score row for {ticker} {fiscal_year}"
                )
            seen_keys.add(key)

            scenarios = _required_text(row, "scenarios_with_use", line) if row.get(
                "scenarios_with_use"
            ) else ""
            scenario_codes = tuple(scenarios.split())
            unknown_codes = sorted(set(scenario_codes) - set(ALL_SCENARIOS))
            if unknown_codes:
                raise ValueError(
                    f"line {line}: unknown taxonomy scenario code(s): "
                    f"{', '.join(unknown_codes)}"
                )
            scores.append(
                CompanyYearScore(
                    company=company,
                    ticker=ticker,
                    fiscal_year=fiscal_year,
                    ai_use_score=ai_use_score,
                    scenarios_with_use=scenario_codes,
                    readiness_score=readiness_score,
                    talk_ratio_pct=talk_ratio_pct,
                    substantive_ai_passages=substantive_ai_passages,
                )
            )

    if not scores:
        raise ValueError("score CSV contains no company-year rows")
    return tuple(sorted(scores, key=lambda score: (score.ticker, score.fiscal_year)))


def load_firm_labels(path: Path = FINAL_FIRMS_FILE) -> dict[str, str]:
    """Load ticker-to-company labels for the full S&P 500 Financials sample."""
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not {"ticker", "company"}.issubset(reader.fieldnames):
            raise ValueError("firm list must include ticker and company columns")
        labels = {}
        for line, row in enumerate(reader, start=2):
            ticker = _required_text(row, "ticker", line)
            company = _required_text(row, "company", line)
            if ticker in labels:
                raise ValueError(f"line {line}: duplicate firm ticker {ticker}")
            labels[ticker] = company
    if not labels:
        raise ValueError("firm list contains no firms")
    return labels


def load_final_company_scores() -> tuple[CompanyYearScore, ...]:
    """Load reviewed company metrics and include zero-score index members."""
    labels = load_firm_labels()
    reviewed = load_company_scores(REVIEWED_SCORES_FILE)
    validate_firm_labels(reviewed, labels)
    reviewed_by_key = {
        (score.ticker, score.fiscal_year): score for score in reviewed
    }

    with SECTOR_FIRM_SCORES_FILE.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        required = {"fiscal_year", "ticker", "ai_use_score"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("sector firm scores are missing required columns")
        scores = []
        seen_keys = set()
        for line, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"line {line}: row contains more values than the header")
            fiscal_year = _integer(row, "fiscal_year", line, minimum=1900)
            ticker = _required_text(row, "ticker", line)
            if ticker not in labels:
                raise ValueError(f"line {line}: unknown firm ticker {ticker}")
            score_value = _float(row, "ai_use_score", line, minimum=0, maximum=100)
            if not score_value.is_integer():
                raise ValueError(f"line {line}: AI Use Score must be a whole number")
            ai_use_score = int(score_value)
            key = (ticker, fiscal_year)
            if key in seen_keys:
                raise ValueError(f"line {line}: duplicate firm score for {ticker} {fiscal_year}")
            seen_keys.add(key)

            detail = reviewed_by_key.get(key)
            if detail and detail.ai_use_score != ai_use_score:
                raise ValueError(
                    f"line {line}: reviewed score for {ticker} {fiscal_year} "
                    "does not match the sector index firm score"
                )
            scores.append(
                CompanyYearScore(
                    company=labels[ticker],
                    ticker=ticker,
                    fiscal_year=fiscal_year,
                    ai_use_score=ai_use_score,
                    scenarios_with_use=detail.scenarios_with_use if detail else (),
                    readiness_score=detail.readiness_score if detail else None,
                    talk_ratio_pct=detail.talk_ratio_pct if detail else None,
                    substantive_ai_passages=(
                        detail.substantive_ai_passages if detail else None
                    ),
                )
            )

    if not scores:
        raise ValueError("sector firm score file contains no company-year rows")
    return tuple(sorted(scores, key=lambda score: (score.ticker, score.fiscal_year)))


def load_sector_index(
    path: Path = SECTOR_INDEX_FILE,
    *,
    allowed_firms: Iterable[str] | None = None,
) -> tuple[SectorYearIndex, ...]:
    """Load and validate the equal- and cap-weighted sector index."""
    allowed_tickers = set(
        SECTOR_FIRM_TICKERS if allowed_firms is None else allowed_firms
    )
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError("sector index CSV is missing its header row")
        missing_columns = set(SECTOR_INDEX_COLUMNS) - set(reader.fieldnames)
        if missing_columns:
            raise ValueError(
                "sector index CSV is missing required columns: "
                f"{', '.join(sorted(missing_columns))}"
            )

        rows = []
        seen_years = set()
        for line, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(
                    f"line {line}: row contains more values than the header"
                )

            fiscal_year = _integer(row, "fiscal_year", line, minimum=1900)
            if fiscal_year in seen_years:
                raise ValueError(
                    f"line {line}: duplicate sector index row for {fiscal_year}"
                )
            seen_years.add(fiscal_year)

            n_firms = _integer(row, "n_firms", line, minimum=1)
            firms = tuple(_required_text(row, "firms", line).split())
            if len(firms) != n_firms or len(set(firms)) != n_firms:
                raise ValueError(
                    f"line {line}: firms must contain {n_firms} unique ticker(s)"
                )
            non_core_firms = sorted(set(firms) - allowed_tickers)
            if non_core_firms:
                raise ValueError(
                    f"line {line}: sector index includes non-core ticker(s): "
                    f"{', '.join(non_core_firms)}"
                )
            rows.append(
                SectorYearIndex(
                    fiscal_year=fiscal_year,
                    n_firms=n_firms,
                    ai_ew=_float(row, "ai_ew", line, minimum=0, maximum=100),
                    ai_cw=_float(row, "ai_cw", line, minimum=0, maximum=100),
                    total_public_float_usd=_integer(
                        row, "total_public_float_usd", line, minimum=1
                    ),
                    firms=firms,
                )
            )

    if not rows:
        raise ValueError("sector index CSV contains no fiscal-year rows")
    return tuple(sorted(rows, key=lambda row: row.fiscal_year))


def validate_firm_labels(
    scores: Sequence[CompanyYearScore],
    firm_labels: Mapping[str, str] = FIRM_LABELS,
) -> None:
    """Ensure every score ticker maps to the dashboard's firm selector labels."""
    for score in scores:
        expected_company = firm_labels.get(score.ticker)
        if expected_company is None:
            raise ValueError(f"score file contains unknown ticker {score.ticker}")
        if expected_company != score.company:
            raise ValueError(
                f"{score.ticker} is labeled {score.company!r} in the score file; "
                f"dashboard expects {expected_company!r}"
            )
