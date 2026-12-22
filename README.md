# officeops

Excel, Word and PDF operations made for the tool calls of language models. Every operation is a plain Python function with a JSON schema, checks its input, and saves safely. No office program, no network.

[![folders](https://github.com/decentralizeallengineering/officeops/actions/workflows/folders.yml/badge.svg)](https://github.com/decentralizeallengineering/officeops/actions/workflows/folders.yml) ![license](https://img.shields.io/badge/license-Apache--2.0-blue)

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

Each folder's README has the list of operations and a first example. To grade the files an agent makes with these, see [agent-evals](https://github.com/decentralizeallengineering/agent-evals).

License: Apache-2.0.
