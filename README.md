![officeops](docs/banner.gif)

# officeops

Excel, Word and PDF operations as Python functions with JSON schemas, for the tool calls of language models. No office program, no network.

The number in the picture: `verify_formulas` on the workbook from the example below: 8 formulas, 0 errors.

Python 3.12+. Apache-2.0.

| folder | what it does |
|---|---|
| [`xlsxops`](xlsxops) | Workbooks: read, write, format, tables, charts, formulas and their values. |
| [`docxops`](docxops) | Documents: headings, tables, styles, and a real table of contents. |
| [`pdfops`](pdfops) | PDF: text, tables, merge, split, fill in forms. |

Install the ones you need:

Ubuntu and Debian refuse `pip install` outside a virtual environment. There, first run `sudo apt install git python3-venv && python3 -m venv .venv && . .venv/bin/activate`.

```
pip install "git+https://github.com/decentralizeallengineering/officeops#subdirectory=xlsxops"
pip install "git+https://github.com/decentralizeallengineering/officeops#subdirectory=docxops"
pip install "git+https://github.com/decentralizeallengineering/officeops#subdirectory=pdfops"
```

Many callers can change the same file at once: each waits its turn, at most 30 seconds, then gets the error `file_locked`. The lock binds these three tools only, not Excel, Word or your own scripts.

## Example

The workbook in the picture, from a CSV file:

```
printf 'Rep,Units,Price\nAda,12,9.5\nBen,7,11\nCleo,20,8.25\nDan,5,14\nEve,9,10\nFay,3,20\n' > sales.csv
```

```python
import xlsxops as X

X.from_csv("sales.xlsx", csv_path="sales.csv")
X.calculated_column("sales.xlsx", header="Total", formula="=[@Units]*[@Price]")
X.total_row("sales.xlsx", columns=["Units", "Total"])
X.chart("sales.xlsx", type="bar", x="Rep", y=["Total"], title="Revenue by rep")
X.verify_formulas("sales.xlsx")["details"]      # {'formulas': 8, 'evaluated': 8, 'error_count': 0, ...}

X.tool_definitions()                            # the same operations as tools for a model
```

Each folder's README has the list of operations and a first example. To grade the files an agent makes with these, see [agent-evals](https://github.com/decentralizeallengineering/agent-evals).

License: Apache-2.0.
