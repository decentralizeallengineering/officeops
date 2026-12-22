![officeops](docs/banner.webp)

# officeops

**Excel, Word and PDF for the tool calls of language models.** Plain Python functions with a JSON schema, checked input and safe saves. No office program, no network.

[![tests](https://img.shields.io/github/actions/workflow/status/decentralizeallengineering/officeops/folders.yml?label=tests&labelColor=000000)](https://github.com/decentralizeallengineering/officeops/actions) [![release](https://img.shields.io/github/v/release/decentralizeallengineering/officeops?color=f0dfae&labelColor=000000)](https://github.com/decentralizeallengineering/officeops/releases) [![python](https://img.shields.io/badge/python-3.12%2B-f0dfae?labelColor=000000)](https://github.com/decentralizeallengineering/officeops#readme) [![license](https://img.shields.io/badge/license-Apache--2.0-f0dfae?labelColor=000000)](LICENSE)

![A Word report with a table of contents and a workbook with formulas and a chart, both made by tool calls](docs/result.png)

| folder | what it does |
|---|---|
| [`xlsxops`](xlsxops) | Workbooks: read, write, format, tables, charts, formulas and their values. |
| [`docxops`](docxops) | Documents: headings, tables, styles, and a real table of contents. |
| [`pdfops`](pdfops) | PDF: text, tables, merge, split, fill in forms. |

Install the ones you need:

```
pip install "git+https://github.com/decentralizeallengineering/officeops#subdirectory=xlsxops"
pip install "git+https://github.com/decentralizeallengineering/officeops#subdirectory=docxops"
pip install "git+https://github.com/decentralizeallengineering/officeops#subdirectory=pdfops"
```

## Example

The workbook in the picture, from a CSV file:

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
