"""Verify the notebook and its exported CSV in two fresh Anaconda kernels."""

from base64 import b64decode
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import csv
import json
import math
import os
import re
import statistics
import sys

import nbformat
from jupyter_client.kernelspec import KernelSpecManager
from nbclient import NotebookClient
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/retail_store_sales.csv"
CLEAN = ROOT / "data/processed/cleaned_retail_store_sales.csv"
NOTEBOOK = ROOT / "notebooks/retail_sales_analysis.ipynb"
SOURCE_SHA = "79181a5ac74a35dbf65063c3850c05183fdb7a15734859b2d8ac272c8b204a93"
PRICE, QUANTITY, TOTAL = "Price Per Unit", "Quantity", "Total Spent"
ITEM, DISCOUNT = "Item", "Discount Applied"
NUMERIC = (PRICE, QUANTITY, TOTAL)
checks = []


def check(description, condition):
    if not condition:
        raise AssertionError(description)
    checks.append(description)
    print(f"PASS {len(checks):02} {description}", flush=True)


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def execute(notebook):
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    return NotebookClient(
        notebook, kernel_name="python3", timeout=180, allow_errors=False
    ).execute(cwd=str(NOTEBOOK.parent))


def outputs_match(left, right):
    for old, new in zip(left.cells, right.cells, strict=True):
        if old.cell_type != "code":
            continue
        if normalized_outputs(old.outputs) != normalized_outputs(new.outputs):
            print(f"Output diagnostic for cell {new.execution_count}:")
            for side, cell in (("left", old), ("right", new)):
                for output in cell.outputs:
                    if output.output_type == "stream":
                        print(side, output.name, ascii(output.text))
                    else:
                        print(side, output.output_type, [(mime, digest_value(content))
                              for mime, content in output.get("data", {}).items()])
            return False
    return True


def normalized_outputs(outputs):
    # Jupyter may split consecutive writes into different stream messages.
    merged = []
    for output in outputs:
        if (merged and output.output_type == "stream" and
                merged[-1]["output_type"] == "stream" and output.name == merged[-1]["name"]):
            merged[-1]["text"] += output.text
        else:
            merged.append(dict(output))
    for output in merged:
        if output["output_type"] == "stream":
            # Optional pandas storage engines report different memory footprints.
            output["text"] = re.sub(r"(?m)^memory usage: [^\n]+", "memory usage: (environment dependent)", output["text"])
        plain = output.get("data", {}).get("text/plain", "")
        if plain.endswith("Name: Transactions, dtype: int64[pyarrow]"):
            # The count values are identical with pandas' native nullable integer.
            data = dict(output["data"])
            data["text/plain"] = plain.removesuffix("int64[pyarrow]") + "Int64"
            output["data"] = data
        if "image/png" in output.get("data", {}):
            # PNG compression can differ between otherwise equivalent installations.
            data = dict(output["data"])
            with Image.open(BytesIO(b64decode(data["image/png"]))) as chart:
                data["image/png"] = (chart.size, chart.mode, sha256(chart.tobytes()).hexdigest())
            output["data"] = data
    return merged


def digest_value(content):
    return sha256(json.dumps(content, sort_keys=True).encode("utf-8")).hexdigest()


def capture_analysis():
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    notebook.cells.insert(0, nbformat.v4.new_code_cell("""
import matplotlib.pyplot as qa_plt
import json as qa_json

qa_charts = []
qa_original_show = qa_plt.show

def qa_show(*args, **kwargs):
    for number in qa_plt.get_fignums():
        for ax in qa_plt.figure(number).axes:
            qa_charts.append({
                "title": ax.get_title(),
                "xlabel": ax.get_xlabel(),
                "ylabel": ax.get_ylabel(),
                "xticks": [tick.get_text() for tick in ax.get_xticklabels()],
                "yticks": [tick.get_text() for tick in ax.get_yticklabels()],
                "bars": [
                    {"type": bars.orientation, "values": list(map(float, bars.datavalues)),
                     "label": bars.get_label(),
                     "edges": [[float(patch.get_x()), float(patch.get_width())] for patch in bars]}
                    for bars in ax.containers if hasattr(bars, "orientation")
                ],
                "lines": [list(map(float, line.get_ydata())) for line in ax.lines],
                "line_x": [[str(x) for x in line.get_xdata()] for line in ax.lines],
                "legend": [text.get_text() for text in ax.get_legend().get_texts()]
                          if ax.get_legend() else [],
            })
    return qa_original_show(*args, **kwargs)

qa_plt.show = qa_show
"""))
    notebook.cells.append(nbformat.v4.new_code_cell("""
print(qa_json.dumps(qa_charts))
print("QA TABLES")
for qa_name in ("missing_counts", "outlier_summary", "category_sales", "monthly_sales",
                "top_items", "payment_counts", "sales_summary", "comparison", "quality",
                "before_stats", "after_stats"):
    qa_table = globals().get(qa_name)
    if hasattr(qa_table, "to_json"):
        if qa_name == "monthly_sales":
            qa_table = qa_table.rename(index=str)
        print(qa_name, qa_table.to_json(orient="split", date_format="iso", double_precision=12))
print("qa_types", qa_json.dumps(df.dtypes.astype(str).to_dict()))
print("qa_reload_equal", qa_json.dumps(reloaded.equals(df)))
print("qa_holdout", qa_json.dumps([holdout.tolist(), training.tolist()]))
print("qa_invalid", qa_json.dumps(int(invalid_count)))
"""))
    instrumented = execute(notebook)
    output_text = "".join(output.text for output in instrumented.cells[-1].outputs
                          if output.output_type == "stream" and output.name == "stdout")
    chart_text, table_text = output_text.split("\nQA TABLES\n")
    tables = {}
    for line in table_text.splitlines():
        name, data = line.split(" ", 1)
        tables[name] = json.loads(data)
    return json.loads(chart_text), tables


def check_export(fields, raw, clean_fields, clean):
    id_column = "Transaction ID"
    check("CSV columns preserve the original schema", all(col in clean_fields for col in fields))
    check("CSV retains 12,575 rows and original transaction ID order", len(clean) == 12575 and
          [r[id_column] for r in raw] == [r[id_column] for r in clean])
    check("Export has no duplicate rows or transaction IDs",
          len({tuple(row.values()) for row in clean}) == len(clean) and
          len({row[id_column] for row in clean}) == len(clean))
    observed_unchanged = True
    for before, after in zip(raw, clean, strict=True):
        for column in fields:
            if before[column]:
                old = before[column]
                new = after[column]
                if column in NUMERIC:
                    old, new = Decimal(old), Decimal(new)
                observed_unchanged &= old == new
    check("Every observed source value survives export", observed_unchanged)
    missing_before = Counter(col for row in raw for col in fields if not row[col])
    missing_after = Counter(col for row in clean for col in fields if not row[col])
    check("Before and after missingness reconciles at field and cell level",
          missing_before == {ITEM: 1213, PRICE: 609, QUANTITY: 604, TOTAL: 604, DISCOUNT: 4199}
          and sum(missing_before.values()) == 7229 and
          sum(any(not row[col] for col in fields) for row in raw) == 4996 and
          missing_after == {DISCOUNT: 4199})
    check("Raw duplicate rows and repeated transaction IDs are absent",
          len({tuple(row.values()) for row in raw}) == len(raw) and
          len({row[id_column] for row in raw}) == len(raw))
    complete = [row for row in raw if all(row[c] for c in NUMERIC)]
    check("All 11,362 complete source triples match exactly with Decimal",
          len(complete) == 11362 and all(
              Decimal(r[PRICE]) * Decimal(r[QUANTITY]) == Decimal(r[TOTAL])
              for r in complete))
    check("Price recovery uses valid, nonzero operands and exactly matches Total Spent / Quantity",
          all(Decimal(a[QUANTITY]) > 0 and Decimal(a[TOTAL]) > 0 and
              Decimal(b[PRICE]) == Decimal(a[TOTAL]) / Decimal(a[QUANTITY])
              for a, b in zip(raw, clean, strict=True) if not a[PRICE]))
    catalog = defaultdict(set)
    reverse_catalog = defaultdict(set)
    for row in raw:
        if row[PRICE] and row[ITEM]:
            key = row["Category"], Decimal(row[PRICE])
            catalog[key].add(row[ITEM])
            reverse_catalog[(row["Category"], row[ITEM])].add(Decimal(row[PRICE]))
    check("Observed catalog has 200 keys and both mapping directions are conflict-free",
          len(catalog) == len(reverse_catalog) == 200 and
          all(len(values) == 1 for values in catalog.values()) and
          all(len(values) == 1 for values in reverse_catalog.values()))
    check("All recovered items equal their catalog lookup",
          all(catalog.get((b["Category"], Decimal(b[PRICE]))) == {b[ITEM]}
              for a, b in zip(raw, clean, strict=True) if not a[ITEM]))
    q = [Decimal(row[QUANTITY]) for row in raw if row[QUANTITY]]
    fill = statistics.median(q)
    check("Unrecoverable quantities use the validated median of 6, equal to rounded observed mean",
          fill == round(statistics.mean(q)) == 6 and
          all(Decimal(b[QUANTITY]) == fill for a, b in zip(raw, clean, strict=True)
              if not a[QUANTITY]))
    check("Every clean quantity is a positive in-range integer and all totals match exactly",
          all(1 <= Decimal(r[QUANTITY]) <= 10 and
              Decimal(r[QUANTITY]) == Decimal(r[QUANTITY]).to_integral_value() and
              Decimal(r[PRICE]) > 0 and
              Decimal(r[PRICE]) * Decimal(r[QUANTITY]) == Decimal(r[TOTAL]) for r in clean))
    check("All 12,575 dates parse and the date range is preserved",
          min(date.fromisoformat(row["Transaction Date"]) for row in clean) == date(2022, 1, 1)
          and max(date.fromisoformat(row["Transaction Date"]) for row in clean) == date(2025, 1, 18))
    check("Nullable discount round trip preserves Unknown, True and False",
          {row[DISCOUNT] for row in clean} == {"", "True", "False"} and
          all(a[DISCOUNT] == b[DISCOUNT] for a, b in zip(raw, clean, strict=True)))
    flags = {
        "price_recovered": PRICE,
        "item_recovered": ITEM,
        "quantity_estimated": QUANTITY,
        "total_spent_estimated": TOTAL,
        "discount_unknown": DISCOUNT,
    }
    for flag, field in flags.items():
        check(f"Exported {flag} has correct row-level provenance",
              all(b[flag] == str(not a[field]) for a, b in zip(raw, clean, strict=True)))
    return missing_before, missing_after


def linear_quantile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    return ordered[lower] + (position - lower) * (ordered[upper] - ordered[lower])


def expected_outliers(rows, field):
    values = [float(row[field]) for row in rows if row[field]]
    q1 = linear_quantile(values, 0.25)
    q3 = linear_quantile(values, 0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    mean = statistics.mean(values)
    sample_std = statistics.stdev(values)
    n = len(values)
    skew = n * sum(((value - mean) / sample_std) ** 3 for value in values) / ((n - 1) * (n - 2))
    return q1, q3, iqr, lower, upper, sum(x < lower or x > upper for x in values), skew


def describe_metrics(raw, clean):
    raw_iqr = {name: expected_outliers(raw, name) for name in NUMERIC}
    clean_iqr = {name: expected_outliers(clean, name) for name in NUMERIC}
    check("Independent observed spending IQR flags exactly 60 retained records above 403.5",
          raw_iqr[TOTAL][4:6] == (403.5, 60) and
          all(before[TOTAL] == after[TOTAL] for before, after in zip(raw, clean, strict=True)
              if before[TOTAL] and float(before[TOTAL]) > 403.5))
    print("Independent Q1/Q3/IQR/lower/upper/count/skew, raw:", raw_iqr)
    print("Independent Q1/Q3/IQR/lower/upper/count/skew, clean:", clean_iqr)
    spending = [Decimal(r[TOTAL]) for r in raw if r[TOTAL]]
    estimate = [Decimal(b[TOTAL]) for a, b in zip(raw, clean, strict=True) if not a[TOTAL]]
    check("Observed, estimated and combined spending reconcile by transaction",
          len(spending) == 11971 and len(estimate) == 604 and
          sum(spending) == 1552071 and
          sum(spending) + sum(estimate) == sum(Decimal(r[TOTAL]) for r in clean))
    print("Independent subtotal / estimate / grand total / recorded mean:",
          sum(spending), sum(estimate), sum(spending) + sum(estimate), statistics.mean(spending))


def sales_counts(raw, clean):
    by_category = Counter()
    by_month = Counter()
    by_item = Counter()
    by_channel_payment = Counter()
    for before, after in zip(raw, clean, strict=True):
        if before[TOTAL]:
            amount = Decimal(before[TOTAL])
            by_category[before["Category"]] += amount
            by_month[before["Transaction Date"][:7]] += amount
        if before[QUANTITY]:
            by_item[after[ITEM]] += Decimal(before[QUANTITY])
        by_channel_payment[(before["Location"], before["Payment Method"])] += 1
    return by_category, by_month, by_item, by_channel_payment


def check_analysis(charts, tables, raw, clean, missing_before, missing_after):
    by_title = {chart["title"]: chart for chart in charts}
    expected_labels = {
        "Missing values in the raw file": ("Missing cells", "Field"),
        "Observed spending distribution": ("Amount", "Transactions"),
        "Observed spending boxplot": ("Amount", ""),
        "Observed spending by category": ("Recorded amount", "Category"),
        "Monthly observed spending": ("Month", "Recorded amount"),
        "Top items by observed units": ("Units", "Item"),
        "Payment methods by sales channel": ("Sales channel", "Transactions"),
    }
    check("Each of seven axes has its expected title and labels, including boxplot without a category axis",
          len(charts) == len(by_title) and
          {name: (c["xlabel"], c["ylabel"]) for name, c in by_title.items()} == expected_labels)
    by_category, by_month, by_item, by_channel_payment = sales_counts(raw, clean)
    missing_chart = by_title["Missing values in the raw file"]
    check("Raw missingness plot shows independent column counts",
          dict(zip(missing_chart["yticks"], missing_chart["bars"][0]["values"], strict=True))
          == missing_before)
    hist = by_title["Observed spending distribution"]["bars"][0]
    amounts = [float(r[TOTAL]) for r in raw if r[TOTAL]]
    hist_counts = []
    edges = [round(left, 10) for left, _ in hist["edges"]]
    last_left, last_width = hist["edges"][-1]
    edges.append(round(last_left + last_width, 10))
    for i, (left, right) in enumerate(zip(edges[:-1], edges[1:], strict=True)):
        count = sum(left <= value < right or (i == len(hist["edges"]) - 1 and value == right)
                    for value in amounts)
        hist_counts.append(count)
    check("Spending histogram contains exactly the 11,971 observed amounts in the correct bins",
          sum(hist_counts) == len(amounts) == 11971 and hist_counts == hist["values"])
    box = by_title["Observed spending boxplot"]
    check("Spending boxplot flier values equal the independently calculated IQR flags",
          sorted(map(float, box["line_x"][-1])) == sorted(v for v in amounts if v > 403.5))
    category_chart = by_title["Observed spending by category"]
    check("Category plot and table both show independent observed spending totals",
          dict(zip(category_chart["yticks"], category_chart["bars"][0]["values"], strict=True))
          == by_category and dict(zip(tables["category_sales"]["index"],
                                    tables["category_sales"]["data"], strict=True)) == by_category)
    month_chart = by_title["Monthly observed spending"]
    plotted_months = [value[:7] for value in month_chart["line_x"][0]]
    check("Monthly plot shows all 37 observed month totals in order and identifies the partial month",
          plotted_months == sorted(by_month) and month_chart["lines"][0] ==
          [by_month[month] for month in plotted_months] and month_chart["legend"] == ["Jan 2025 (partial)"])
    item_chart = by_title["Top items by observed units"]
    items = item_chart["yticks"]
    plotted_units = item_chart["bars"][0]["values"]
    check("Top-five item plot matches observed quantities, including the two items tied on 628",
          len(items) == 5 and plotted_units == [by_item[item] for item in items] and
          sorted(plotted_units, reverse=True) == sorted(by_item.values(), reverse=True)[:5])
    payment_chart = by_title["Payment methods by sales channel"]
    check("Payment plot has correct channel-by-method counts",
          {(channel, bar["label"]): value for bar in payment_chart["bars"]
           for channel, value in zip(payment_chart["xticks"], bar["values"], strict=True)}
          == by_channel_payment)
    quality = tables["quality"]
    check("Notebook's before/after quality table matches independent counts",
          quality["columns"] == ["Before", "After"] and quality["data"] ==
          [[missing_before[field], missing_after[field]] for field in quality["index"]])
    check("In-kernel quality screen finds no invalid values beyond separately tracked blanks",
          tables["qa_invalid"] == 0)
    summary = tables["sales_summary"]
    check("Notebook spending table reconciles the observed and estimated values and counts",
          summary["data"] == [["Observed", 11971, 1552071], ["Estimated contribution", 604, 85296],
                              ["Combined", 12575, 1637367]])
    for table_name, rows in (("before_stats", raw), ("after_stats", clean)):
        table = tables[table_name]
        for i, field in enumerate(table["columns"]):
            values = [float(row[field]) for row in rows if row[field]]
            expected = [statistics.mean(values), statistics.median(values), statistics.variance(values)]
            actual = [row[i] for row in table["data"]]
            check(f"Independent mean, median and sample variance agree for {table_name} {field}",
                  table["index"] == ["mean", "median", "var"] and
                  all(math.isclose(a, e, rel_tol=1e-10) for a, e in zip(actual, expected, strict=True)))
    summary = tables["outlier_summary"]
    for (stage, field), actual in zip(summary["index"], summary["data"], strict=True):
        *fences_and_count, skew = expected_outliers(raw if stage == "Observed" else clean, field)
        expected = [skew, *fences_and_count]
        check(f"Notebook skewness, IQR fences and count independently reproduced for {stage} {field}",
              summary["columns"] == ["Skewness", "Q1", "Q3", "IQR", "Lower", "Upper", "Flags"] and
              all(math.isclose(a, e, rel_tol=1e-9) for a, e in zip(actual, expected, strict=True)))
    values = [float(row[QUANTITY]) for row in raw if row[QUANTITY]]
    observed_stats = [statistics.mean(values), statistics.median(values)]
    filled_variance = statistics.variance(values + [6] * 604)
    methods = tables["comparison"]["data"]
    check("Mean and median comparison computes both observed statistics and the filled variance",
          [row[0] for row in methods] == ["Rounded mean", "Median"] and
          [row[2] for row in methods] == [6, 6] and
          all(math.isclose(row[1], stat, rel_tol=1e-10) and
              math.isclose(row[4], filled_variance, rel_tol=1e-10)
              for row, stat in zip(methods, observed_stats, strict=True)))


def main():
    check("Source SHA-256 matches the project baseline before execution", digest(RAW) == SOURCE_SHA)
    fields, raw = read_rows(RAW)
    check("Independent CSV reader sees 12,575 rows by 11 fields", len(raw) == 12575 and len(fields) == 11)
    spec = KernelSpecManager().get_kernel_spec("python3")
    check("Python 3 (ipykernel) resolves to the same Python as this script",
          os.path.samefile(spec.argv[0], sys.executable))
    submitted = nbformat.read(NOTEBOOK, as_version=4)
    first = execute(nbformat.read(NOTEBOOK, as_version=4))
    check("First fresh execution order is complete and sequential",
          [c.execution_count for c in first.cells if c.cell_type == "code"] ==
          list(range(1, 1 + sum(c.cell_type == "code" for c in first.cells))))
    export_sha = digest(CLEAN)
    clean_fields, clean = read_rows(CLEAN)
    missing_before, missing_after = check_export(fields, raw, clean_fields, clean)
    describe_metrics(raw, clean)
    second = execute(nbformat.read(NOTEBOOK, as_version=4))
    check("Second fresh execution produced byte-identical CSV", export_sha == digest(CLEAN))
    check("Second fresh execution produced identical cell output",
          outputs_match(first, second))
    check("Canonical notebook contains reproducible executed output",
          outputs_match(submitted, first) and
          [c.execution_count for c in submitted.cells if c.cell_type == "code"] ==
          [c.execution_count for c in first.cells if c.cell_type == "code"])
    charts, tables = capture_analysis()
    check_analysis(charts, tables, raw, clean, missing_before, missing_after)
    types = tables["qa_types"]
    check("In-kernel CSV reload has the same values and data types, including nullable fields",
          tables["qa_reload_equal"] and types[QUANTITY] == "Int64" and
          types[DISCOUNT] == "boolean" and types["Transaction Date"].startswith("datetime64"))
    holdout, training = tables["qa_holdout"]
    fills = [round(statistics.mean(training)), round(statistics.median(training))]
    metrics = [statistics.mean(abs(value - fill) for value in holdout) for fill in fills]
    check("Holdout comparison evaluates 604 masked observed rows with independent MAE calculations",
          len(holdout) == 604 and len(holdout) + len(training) == 11971 and
          all(math.isclose(row[3], mae, rel_tol=1e-10)
              for row, mae in zip(tables["comparison"]["data"], metrics, strict=True)))
    print("Chart audit (titles, labels, plotted numeric data):")
    for chart in charts:
        print(json.dumps(chart))
    check("Raw CSV SHA-256 still matches after all three runs", digest(RAW) == SOURCE_SHA)
    check("Instrumented execution produced the same export bytes", digest(CLEAN) == export_sha)
    print(f"All {len(checks)} assertions passed. Processed CSV SHA-256 {export_sha}.", flush=True)
    print(f"Canonical notebook SHA-256 {digest(NOTEBOOK)}.", flush=True)


if __name__ == "__main__":
    main()
