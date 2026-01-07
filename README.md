# Attention Stock Monitor

CLI tool that fetches TWSE (TSE) and TPEx (OTC) attention stock data, applies rule-based screening, and outputs a risk table plus a CSV report.

## Requirements
- Python 3.10+
- Dependencies in `requirements.txt`

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
python main.py --days 10
```

You will be prompted:
```
請輸入今日已公布自結的股票代號（用空白分隔）：
```
Enter codes separated by spaces (or leave blank to mark all as unannounced).

Optional CSV output path:
```bash
python main.py --days 10 --output /path/to/report.csv
```

## Output
- Console: table with columns
  - 市場, 代號, 名稱, 風險評級, 觸發原因, 最後注意日, 狀態, 成交量放大倍數, 漲幅%, TSE第一款
- CSV: UTF-8 with BOM
  - Default path: `output/attention_{start}_{end}.csv`
  - `{start}` and `{end}` are the earliest and latest dates in the latest N trading days, formatted as `YYYYMMDD`

## Notes
- CSV is fetched first; HTML is used as fallback if CSV parsing fails.
- CSV source encoding is Big5/CP950; HTML is UTF-8.
- Rule summary:
  - TSE: 6-day count >= 3 (excluding 第十款) OR latest TSE date contains 第一/第二/第三款
  - OTC: 6-day count >= 3 (excluding 第十款)

## Files
- `main.py`: entry point
- `attention/`: core logic (fetch, parse, analysis, output)
- `SPEC.md`: detailed specification
- `PLAN.md`: implementation plan
