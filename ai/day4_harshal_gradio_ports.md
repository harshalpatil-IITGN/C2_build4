# Gradio port correction | Harshal Patil | Codex GPT-6.1

## Request and change

The user reported that both Gradio commands failed because port 7860 was
unavailable. Two servers from the earlier demo occupied ports 7860 and 7861.
Confirmed their command lines and stopped those processes.

Changed gradio/app.py to let Gradio select an available port by default.
An explicit --port still requests one port and is validated as 1 through 65535.
Updated gradio/README.md to use the URL printed at startup.

## Verification

Held port 7860 open and verified HTTP configuration responses from offline
and hosted modes on 7861. Stopped the temporary verification servers.
Hosted startup made no model requests.
