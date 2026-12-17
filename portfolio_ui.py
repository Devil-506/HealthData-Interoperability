from pathlib import Path
import pandas as pd
import json
import streamlit as st

def intro(title, workflow):
    with st.container(border=True):
        st.caption("BIOMEDICAL ENGINEERING")
        st.subheader(title)
        for i,(col,step) in enumerate(zip(st.columns(3),workflow.split(" → ")),1):
            col.caption(f"STEP {i:02d}")
            col.write(step)
    st.sidebar.divider()
    st.sidebar.caption("Educational prototype · No clinical validation")

def measurements(report):
    return {name.replace("_", " "): int(ok) for name, ok in report["checks"].items()}


def comparison(reference, current=None):
    frame = pd.DataFrame({"Reference": measurements(reference)})
    if current is not None:
        run = pd.Series(measurements(current))
        if set(run.index) != set(frame.index):
            raise ValueError("The experimental conditions differ from the saved run.")
        frame["This run"] = run
        frame["Difference"] = frame["This run"] - frame["Reference"]
    return frame.rename_axis("Measurement")


def evidence_panel(evaluate):
    st.divider()
    st.header("Engineering evidence")
    st.caption("Run the extended validation on this host. Results are computed at runtime.")
    if st.button("Run extended validation",key="extended_validation"):
        with st.spinner("Running engineering checks"):
            st.session_state["validation_report"]=evaluate()
    reference = json.loads(Path(__file__).with_name("docs").joinpath("validation.json").read_text())
    st.subheader("API contract")
    st.caption("Reference = published run. Difference = this run minus reference. Checks use 1 for pass and 0 for failure.")
    try:
        frame = comparison(reference, st.session_state.get("validation_report"))
    except ValueError as exc:
        st.warning(str(exc))
    else:
        st.dataframe(frame)
        st.download_button("Export measurements CSV", frame.to_csv(), "HealthData-Interoperability-comparison.csv", "text/csv")
    if "validation_report" in st.session_state:
        report=st.session_state["validation_report"]
        st.json(report,expanded=False)
        st.download_button("Download validation report",json.dumps(report,indent=2,allow_nan=False),"validation.json","application/json")
    with st.expander("Scope and limitations"):
        st.write("AI-assisted educational prototype. Not a validated clinical device or production service. See README and SECURITY.md for methods and limitations.")
