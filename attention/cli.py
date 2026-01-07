import argparse
import sys

from . import analysis, fetch, output
from .utils import split_codes


PROMPT = "請輸入今日已公布自結的股票代號（用空白分隔）："


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Attention stock monitor")
    parser.add_argument("--days", type=int, default=10, help="Number of trading days to analyze")
    parser.add_argument("--output", type=str, default=None, help="CSV output path")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.days <= 0:
        print("--days must be a positive integer", file=sys.stderr)
        return 2

    raw = input(PROMPT)
    announced = set(split_codes(raw))

    result = fetch.fetch_all()
    for warning in result.warnings:
        print(f"Warning: {warning}", file=sys.stderr)

    if not result.rows:
        print("No data fetched from either market.", file=sys.stderr)
        return 1

    filtered_rows, latest_dates = analysis.filter_by_latest_dates(result.rows, args.days)
    if not filtered_rows:
        print("No rows found within the requested date window.", file=sys.stderr)
        return 1

    report_rows = analysis.build_report(filtered_rows)
    output.print_table(report_rows, announced)
    csv_path = output.write_csv(report_rows, announced, args.output, latest_dates)
    print(f"CSV saved to {csv_path}")
    return 0
