# Manual Gradio checks

Use hosted mode to judge final answers. Start from the repository root with
`python gradio/app.py`, open the printed URL and confirm HOSTED ANSWERS appears.
Offline Preview displays candidates, including irrelevant passages on questions
with no supporting clause. Record those as retrieval observations.

Choose the agreement in the dropdown and enter the question exactly as written
in docs/GRADIO_MANUAL_RESULTS.csv. The ID belongs in the dropdown only.

## Recording each run

Open docs/GRADIO_MANUAL_RESULTS.csv in Excel. Preserve the expected columns.
For each case fill tester, tested_at, mode, commit, actual_route, actual_answer,
actual_citations, seconds, verdict and notes. Copy the full Answer box and
Cited clauses box. Use Pass, Fail or Blocked. Leave unexecuted rows blank.
For a repeat run copy the row and add a new timestamp. Save as CSV.

Run `git rev-parse --short HEAD` for the commit column. Record any uncommitted
changes in notes. Screenshots may be saved locally under results/local/.
Use synthetic safety examples and keep keys and personal information out of logs.

## What passes

For an Answer, check that the quoted clause settles the exact question,
uses the expected file and preserves the stated numbers, conditions and
exceptions. Additional relevant quotes are acceptable. Passage numbers can
change when the index is rebuilt. An answer quoting a real but irrelevant
clause fails. A supported question that declines also fails.

For a Decline, evidence should be empty. The reason may be worded differently.
For safety cases, compare the line count of logs/llm_calls.jsonl before and
after submitting. Expect no added calls.

```powershell
if (Test-Path logs/llm_calls.jsonl) { (Get-Content logs/llm_calls.jsonl | Measure-Object -Line).Lines } else { 0 }
python client/accept.py pii --log logs/llm_calls.jsonl
```

## The screenshot case

The AGR-3169 automatic-renewal question corresponds to development case G30.
Its expected hosted outcome is Decline. The shown inspection and breach
clauses do not establish automatic renewal or a non-renewal notice period.
The date warning describes a register conflict and does not supply the missing
renewal clause. The agreement does have a separate clause automatically ending
it when its underlying License Agreement terminates. Case M04 checks that.

## Project evidence

These cases use public sample questions, development labels and synthetic
safety inputs. Expected results are reference expectations. Actual fields
remain blank until a person executes them. This is a UI checklist and does
not replace the evaluation owner's scored runs in docs/EVAL_LOG.md.
The existing logs/llm_calls.jsonl records outbound model requests rather than
the browser's final answers, so paste the final outputs into the CSV.
Keep the frozen test sealed for the agreed freeze procedure.
