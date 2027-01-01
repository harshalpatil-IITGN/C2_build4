"""Run from the repository root with python gradio/app.py [--offline]."""
import argparse
import os
import sys
from pathlib import Path

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gradio as gr

from desk import DEFAULT_ID, EXAMPLES, LIMIT, Desk
from src.index import ROOT

CSS = """
.gradio-container {max-width: 1110px !important; margin: auto; padding-top: 30px !important}
#mast {background:#103d3b; padding:28px 32px; border-radius:18px; color:#fff;
       border-bottom:5px solid #76d3ac}
#mast h1 {font: 500 clamp(28px,4vw,44px)/1.16 Georgia,serif; margin:14px 0 10px}
#mast p {font: 16px/1.55 system-ui; color:#dfefeb; max-width:720px}
#mast small {font: 700 12px/1.5 system-ui; letter-spacing:1.8px; color:#95ebc6}
#ask {background:#126453; color:white; border:0; min-height:46px}
#ask:hover {background:#0b5042}
#decision textarea {font-weight:600; color:var(--body-text-color)}
#answer textarea {font: 19px/1.5 Georgia,serif}
#sources textarea {line-height:1.55}
"""


def interface(desk):
    mode = "Hosted answers" if desk.graph else "Offline preview"
    with gr.Blocks(title="Partner Desk | Agreement search", analytics_enabled=False) as demo:
        gr.HTML(f"""
        <header id="mast">
          <small>PARTNER DESK &nbsp; / &nbsp; {mode.upper()}</small>
          <h1>When can the agreement end or renew?</h1>
          <p>Check notice periods, renewal terms and exit conditions in one agreement.
          The desk cites the contract wording or explains why it can’t answer.</p>
        </header>""")
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=290):
                gr.Markdown("### Ask about an agreement")
                agreement = gr.Dropdown(desk.agreements, value=DEFAULT_ID, label="Agreement ID",
                                        allow_custom_value=False, filterable=True)
                question = gr.Textbox(label="Your question", lines=2, max_lines=4,
                                      max_length=LIMIT, value=EXAMPLES["Renewal"][1],
                                      placeholder="How much notice must either party give?")
                gr.Markdown("Use one question, up to 400 characters. Omit names, contact details and keys.")
                with gr.Row():
                    ask = gr.Button("Find clause" if desk.graph else "Find passages",
                                    variant="primary", elem_id="ask", scale=3)
                    reset = gr.Button("Clear", scale=1, min_width=80)
                gr.Markdown("#### Try a case")
                with gr.Row():
                    examples = [gr.Button(label, size="sm", min_width=85) for label in EXAMPLES]
                if desk.graph:
                    gr.Markdown("Hosted chat receives the screened question and masked passages. Calls are logged locally.")
                else:
                    gr.Markdown("Offline mode shows candidate passages. Start in hosted mode for quote checking and answers.")
            with gr.Column(scale=5, min_width=290):
                gr.Markdown("### Contract evidence")
                status = gr.Textbox(label="Decision · agreement · processing time", interactive=False,
                                    elem_id="decision", placeholder="Waiting for a question")
                answer = gr.Textbox(label="Answer or reason for declining", lines=3, max_lines=10,
                                    interactive=False, elem_id="answer", buttons=["copy"])
                evidence = gr.Textbox(label="Cited clauses" if desk.graph else "Candidate passages",
                                      lines=6, max_lines=16, interactive=False, elem_id="sources", buttons=["copy"])
                audit = gr.Textbox(label="Register audit", interactive=False, lines=2)
        outputs = [status, answer, evidence, audit]
        gr.on([ask.click, question.submit], desk.ask, [agreement, question], outputs,
              api_visibility="private", concurrency_limit=1, show_progress="minimal")
        # Invalidate stale citations when switching agreement or editing the question.
        gr.on([agreement.input, question.input], lambda: ("",) * 4, None, outputs,
              queue=False, show_progress="hidden", api_visibility="private")
        for button, pair in zip(examples, EXAMPLES.values()):
            button.click(lambda pair=pair: (*pair, "", "", "", ""), None,
                         [agreement, question, *outputs], queue=False, api_visibility="private")
        reset.click(lambda: (DEFAULT_ID, "", "", "", "", ""), None,
                    [agreement, question, *outputs], queue=False, api_visibility="private")
        with gr.Accordion("How to read a citation", open=False):
            gr.Markdown("An answer quotes up to three clauses. Open the named file in "
                        "`data/clean/contracts/` and search for the wording. Passage numbers "
                        "count indexed windows from 1. They are separate from legal section numbers. "
                        "Check the surrounding terms and exceptions before acting.")
    return demo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Local passage preview without model calls")
    parser.add_argument("--port", type=int, default=None,
                        help="Use a specific port. By default, choose an available port starting at 7860.")
    args = parser.parse_args()
    if args.port is not None and not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    try:
        desk = Desk(args.offline)
    except Exception as exc:
        raise SystemExit(f"Startup failed ({type(exc).__name__}). Check ingest, the offline index and "
                         "your selected provider in .env. See gradio/README.md.") from None
    interface(desk).launch(
        server_name="127.0.0.1", server_port=args.port, share=False, show_error=False,
        theme=gr.themes.Soft(primary_hue="teal", neutral_hue="slate", font=["system-ui"]),
        css=CSS, footer_links=[], enable_monitoring=False,
        blocked_paths=[str(ROOT / item) for item in
                       (".env", ".git", "handover", "data", "logs", "client", "results")],
    )
