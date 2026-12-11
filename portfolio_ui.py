import json
import streamlit as st

def intro(title, workflow):
    with st.container(border=True):
        st.caption("MEDTECH ENGINEERING LAB / V4")
        st.subheader(title)
        for i,(col,step) in enumerate(zip(st.columns(3),workflow.split(" → ")),1):
            col.caption(f"STEP {i:02d}")
            col.write(step)
    st.sidebar.divider()
    st.sidebar.caption("Educational prototype · No clinical validation")

def evidence_panel(evaluate):
    st.divider()
    st.header("Engineering evidence")
    st.caption("Run the extended validation on this host. Results are computed at runtime.")
    if st.button("Run extended validation",key="extended_validation"):
        with st.spinner("Running engineering checks"):
            st.session_state["validation_report"]=evaluate()
    if "validation_report" in st.session_state:
        report=st.session_state["validation_report"]
        st.json(report,expanded=False)
        st.download_button("Download validation report",json.dumps(report,indent=2,allow_nan=False),"validation.json","application/json")
    with st.expander("Scope and limitations"):
        st.write("AI-assisted educational prototype. Not a validated clinical device or production service. See README and SECURITY.md for methods and limitations.")
