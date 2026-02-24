"""
FieldBrain — Edge-Native Field Technician AI Assistant
Gradio UI entry point.

Run: python main.py
"""

import os
import sys
import gradio as gr

# Ensure project root is importable from any working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.graph import run_diagnosis


# ── Example faults for the demo ───────────────────────────────────────────────
EXAMPLES = [
    ["Hydraulic pump on Unit 47 cavitating at startup, pressure drops to 0 after 30 seconds. Fluid looks milky."],
    ["Excavator Caterpillar 320 won't start. Battery reads 12V but starter motor clicks once and stops. Glow plug warning light on."],
    ["Track keeps derailing on the left side of the Komatsu PC200. Excessive play in front idler. Lots of noise from undercarriage."],
    ["Air compressor not building pressure above 60 PSI. Safety relief valve keeps venting. Moisture visible in drain."],
    ["Temperature gauge spiking to red on Volvo D13 engine. Coolant level normal. White smoke from exhaust."],
    ["machine broken"],  # Edge case — vague input
]


# ── Core diagnosis function ────────────────────────────────────────────────────

def diagnose(fault_description: str):
    """
    Run the LangGraph agent and return formatted outputs for the Gradio UI.
    Yields intermediate status updates, then final results.
    """
    if not fault_description or not fault_description.strip():
        yield (
            "Please enter a fault description.",
            "",
            gr.update(visible=False),
            gr.update(visible=False),
        )
        return

    # Step 1: Running (show progress)
    yield (
        "_Analyzing fault description..._",
        "_Searching parts catalog..._",
        gr.update(visible=False),
        gr.update(visible=False),
    )

    try:
        result = run_diagnosis(fault_description.strip())
    except Exception as e:
        yield (
            f"**Error during diagnosis:**\n\n{str(e)}\n\n"
            "Ensure Ollama is running (`ollama serve`) and models are pulled.",
            "",
            gr.update(visible=False),
            gr.update(visible=False),
        )
        return

    analysis = result.get("fault_analysis", {})
    recommendations = result.get("recommendations", [])
    report_path = result.get("report_path", "")

    # ── Format fault analysis (left column) ──────────────────────────────────
    severity = analysis.get("severity", "Unknown")
    severity_icon = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}.get(severity, "⚪")

    analysis_md = f"""### Fault Analysis

**Equipment:** {analysis.get("equipment_type", "Unknown")}

**Severity:** {severity_icon} {severity}

**Symptoms:**
{chr(10).join(f"- {s}" for s in analysis.get("symptoms", []))}

**Root Cause:**
> {analysis.get("likely_root_cause", "Unable to determine")}
"""

    # ── Format recommendations (right column) ─────────────────────────────────
    if not recommendations:
        recs_md = "_No parts recommendations generated._"
    else:
        conf_icons = {"High": "🟢 HIGH", "Medium": "🟡 MEDIUM", "Low": "🔴 LOW"}
        recs_md = "### Top 3 Part Recommendations\n\n"
        for rec in recommendations:
            conf = rec.get("confidence", "Low")
            conf_display = conf_icons.get(conf, conf)
            avail = rec.get("availability", "Unknown")
            avail_icon = "✅" if avail == "In Stock" else ("⚠️" if avail == "Low Stock" else "⏳")
            recs_md += (
                f"**{rec.get('rank', '?')}. [{rec.get('sku', 'N/A')}]** {rec.get('name', 'Unknown')}\n\n"
                f"&nbsp;&nbsp;&nbsp;Confidence: **{conf_display}** &nbsp;|&nbsp; "
                f"Price: **${rec.get('price_usd', 0):.2f}** &nbsp;|&nbsp; "
                f"{avail_icon} {avail}\n\n"
                f"&nbsp;&nbsp;&nbsp;_{rec.get('reason', '')}_\n\n"
                "---\n\n"
            )

    # Show PDF download if report was generated
    if report_path and os.path.exists(report_path):
        pdf_visible = gr.update(visible=True, value=report_path)
    else:
        pdf_visible = gr.update(visible=False)

    yield (
        analysis_md,
        recs_md,
        pdf_visible,
        gr.update(visible=True),  # show results row
    )


# ── Gradio UI ──────────────────────────────────────────────────────────────────

CSS = """
#title-row {
    background: #1a2e4a;
    padding: 16px 20px;
    border-radius: 8px;
    margin-bottom: 8px;
}
#title-row h1 {
    color: white !important;
    margin: 0;
    font-size: 1.6rem;
}
#title-row p {
    color: #aabbcc !important;
    margin: 4px 0 0 0;
    font-size: 0.9rem;
}
#diagnose-btn {
    background: #e87722 !important;
    color: white !important;
    font-size: 1rem !important;
    padding: 10px 24px !important;
}
#diagnose-btn:hover {
    background: #c9631a !important;
}
.analysis-col, .recs-col {
    background: #f9f9f9;
    border-radius: 6px;
    padding: 12px;
    min-height: 300px;
}
#pdf-download {
    background: #1a2e4a !important;
    color: white !important;
}
"""

def build_ui():
    with gr.Blocks(css=CSS, title="FieldBrain — Edge AI Field Technician") as demo:

        # Title
        with gr.Row(elem_id="title-row"):
            gr.HTML("""
                <h1>&#128295; FieldBrain</h1>
                <p>Edge-Native Field Technician AI &nbsp;&#8226;&nbsp; &#9679; Running fully offline &nbsp;&#8226;&nbsp; Powered by Phi-3 Mini + FAISS</p>
            """)

        # Input row
        with gr.Row():
            with gr.Column(scale=5):
                fault_input = gr.Textbox(
                    label="Describe the fault",
                    placeholder=(
                        "e.g. Hydraulic pump on Unit 47 cavitating at startup, "
                        "pressure drops to 0 after 30 seconds..."
                    ),
                    lines=4,
                    max_lines=10,
                )
            with gr.Column(scale=1, min_width=160):
                diagnose_btn = gr.Button(
                    "Diagnose & Find Parts",
                    variant="primary",
                    elem_id="diagnose-btn",
                )

        # Example inputs
        gr.Examples(
            examples=EXAMPLES,
            inputs=fault_input,
            label="Example fault descriptions (click to load)",
        )

        # Results row (hidden until diagnosis completes)
        with gr.Row(visible=False) as results_row:
            with gr.Column(elem_classes=["analysis-col"]):
                analysis_output = gr.Markdown(value="", label="Fault Analysis")
            with gr.Column(elem_classes=["recs-col"]):
                recs_output = gr.Markdown(value="", label="Part Recommendations")

        # PDF download (hidden until report is ready)
        with gr.Row():
            pdf_download = gr.File(
                label="Download Service Report PDF",
                visible=False,
                elem_id="pdf-download",
                file_types=[".pdf"],
            )

        # Wire up
        diagnose_btn.click(
            fn=diagnose,
            inputs=[fault_input],
            outputs=[analysis_output, recs_output, pdf_download, results_row],
        )
        fault_input.submit(
            fn=diagnose,
            inputs=[fault_input],
            outputs=[analysis_output, recs_output, pdf_download, results_row],
        )

    return demo


if __name__ == "__main__":
    demo = build_ui()
    demo.queue()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
    )
