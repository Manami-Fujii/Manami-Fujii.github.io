"""Prepare a UTF-8 publication CSV from a researchmap CSV or Excel export."""
import csv
from datetime import date, datetime
from io import StringIO
from pathlib import Path
import re

DATE_COLUMNS = {"published_papers": "出版年月", "presentations": "発表年月日"}
TITLES = ("タイトル(日本語)", "タイトル(英語)")
VISIBILITY = "公開の有無"


def cell_text(value, column):
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m") if column in DATE_COLUMNS.values() else value.strftime("%Y-%m-%d")
    text = "" if value is None else str(value).strip()
    if column in DATE_COLUMNS.values():
        match = re.fullmatch(r"(\d{4})[/-](\d{1,2})(?:[/-]\d{1,2})?(?: 00:00:00)?", text)
        if match and 1 <= int(match[2]) <= 12:
            return f"{match[1]}-{int(match[2]):02d}"
    return text


def load_export(path, date_column):
    if path.suffix.lower() == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise ValueError("Excel の読み込みには py -m pip install openpyxl が必要です。") from exc
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            name = input(f"シート名（Enter で {book.sheetnames[0]}）: ").strip()
            if name and name not in book.sheetnames:
                raise ValueError("入力したシート名が見つかりません。")
            rows = list(book[name or book.sheetnames[0]].values)
        finally:
            book.close()
    elif path.suffix.lower() == ".csv":
        raw = path.read_bytes()
        try:
            decoded = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            decoded = raw.decode("cp932")
        rows = list(csv.reader(StringIO(decoded, newline="")))
    else:
        raise ValueError("拡張子が .csv または .xlsx のファイルを選んでください。")

    for index, row in enumerate(rows[:10]):
        header = [cell_text(value, "") for value in row]
        if {date_column, VISIBILITY}.issubset(header) and any(title in header for title in TITLES):
            break
    else:
        raise ValueError("業績の見出し行が見つかりません。業績の種類、シート名、列名を確認してください。")
    names = [name for name in header if name]
    if len(names) != len(set(names)):
        raise ValueError("同じ名前の列が複数あります。")
    return [
        {name: cell_text(value, name) for name, value in zip(header, row) if name}
        for row in rows[index + 1:]
        if any(value is not None and str(value).strip() for value in row)
    ]


def merge_rows(existing, incoming, columns, date_column, update_existing):
    def keys(row):
        identifier = row.get("ID", "").strip()
        if identifier and identifier.lower() != "null":
            yield ("id", identifier)
        for title in (row.get(name, "") for name in TITLES):
            normalized = " ".join(title.casefold().split())
            if normalized and normalized != "null":
                yield ("title", normalized, cell_text(row.get(date_column), date_column))

    rows = [row.copy() for row in existing]
    index = {}
    for number, row in enumerate(rows):
        for key in keys(row):
            index.setdefault(key, set()).add(number)

    added = updated = skipped = 0
    for row in incoming:
        visibility = row.get(VISIBILITY, "").casefold()
        supplied_keys = list(keys(row))
        if visibility != "disclosed" or not any(key[0] == "title" for key in supplied_keys):
            skipped += 1
            continue
        by_id = next((index[key] for key in supplied_keys if key[0] == "id" and index.get(key)), set())
        matches = by_id or set().union(*(index.get(key, set()) for key in supplied_keys if key[0] == "title"))
        if len(matches) > 1:
            raise ValueError("同じ業績に見える既存行が複数あります。CSV の ID・タイトル・日付を確認してください。")
        if matches:
            number = next(iter(matches))
            if not update_existing:
                skipped += 1
                continue
            changes = {column: row[column] for column in columns if row.get(column, "").lower() not in ("", "null")}
            candidate = rows[number] | changes
            if candidate == rows[number]:
                skipped += 1
                continue
            for key in keys(rows[number]):
                index[key].discard(number)
            rows[number] = candidate
            updated += 1
        else:
            number = len(rows)
            rows.append({column: row.get(column, "") for column in columns})
            added += 1
        for key in keys(rows[number]):
            index.setdefault(key, set()).add(number)
    return rows, added, updated, skipped


def main():
    kind = input("業績の種類 [1: 論文 / 2: 学会発表]: ").strip()
    if kind not in {"1", "2"}:
        raise ValueError("1 または 2 を入力してください。")
    name = {"1": "published_papers", "2": "presentations"}[kind]
    source = Path(input("追加する CSV または Excel のパス: ").strip().strip('"'))
    mode = input("更新方法 [Enter/1: 新規だけ追加 / 2: 追記と既存項目の更新]: ").strip()
    if mode not in {"", "1", "2"}:
        raise ValueError("Enter、1、2 のいずれかを選んでください。")

    current = Path(__file__).resolve().parents[1] / "_data" / f"{name}.csv"
    with current.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        existing = list(reader)
    incoming = load_export(source, DATE_COLUMNS[name])
    rows, added, updated, skipped = merge_rows(existing, incoming, columns, DATE_COLUMNS[name], mode == "2")
    print(f"追加 {added} 件 / 更新 {updated} 件 / 対象外・変更なし {skipped} 件 / 出力合計 {len(rows)} 件")
    if not added and not updated:
        print("変更がないため、CSV は出力しません。")
        return
    destination = source.resolve().parent / "publication_upload" / current.name
    destination.parent.mkdir(exist_ok=True)
    with destination.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f"GitHub にアップロードする CSV: {destination}")


if __name__ == "__main__":
    try:
        main()
    except FileExistsError as exc:
        raise SystemExit(f"出力が既にあります。前回の出力を別の場所に移してから再実行してください。\n{exc.filename}")
    except (OSError, ValueError, csv.Error) as exc:
        raise SystemExit(f"エラー: {exc}")
