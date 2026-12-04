"""Run the offline Bluestock ETL and produce versioned analytics inputs."""

import argparse
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.compute_metrics import compute_metrics
from scripts.etl_pipeline import build_database, clean_inputs
from scripts.recommender import build_scorecard

ROOT = Path(__file__).resolve().parent
LOGGER = logging.getLogger(__name__)


def run_pipeline(raw_dir, output_dir):
    """Publish a complete output directory after all stages and checks pass."""
    if output_dir.exists():
        raise FileExistsError(f"Choose a new output directory: {output_dir}")
    frames = clean_inputs(raw_dir)
    analytics = compute_metrics(frames["nav_history"], frames["benchmark_indices"], frames["fund_master"])
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output_dir.parent) as tmp:
        build = Path(tmp) / "run"
        processed = build / "processed"
        database = build / "db"
        processed.mkdir(parents=True)
        database.mkdir()
        build_database(frames, ROOT / "sql" / "schema.sql", database / "bluestock_mutual_fund.db")
        for name, frame in frames.items():
            frame.to_csv(processed / f"{name}.csv", index=False)
        for name, frame in zip(("performance_metrics", "alpha_beta", "tracking_error"), analytics):
            frame.to_csv(processed / f"{name}.csv", index=False)
        build_scorecard(analytics[0]).to_csv(processed / "fund_scorecard.csv", index=False)
        build.rename(output_dir)
    LOGGER.info("Completed pipeline in %s", output_dir)


def main():
    """Parse input and output directories and run the project."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--output-dir", required=True, type=Path)
    options = parser.parse_args()
    run_pipeline(options.raw_dir.resolve(), options.output_dir.resolve())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    main()
