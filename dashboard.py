import streamlit as st
from portfolio_ui import intro,evidence_panel
from validation import evaluate as extended_evaluate
import json
from main import Store
st.set_page_config(page_title="HealthData Interoperability",page_icon="🧬",layout="wide")
st.title("HealthData Interoperability")
st.caption("HEALTH INFORMATICS / RESOURCE EXCHANGE")
st.warning("FHIR-inspired educational subset, not a conformant FHIR server. Synthetic records only; no real patient data.")
intro("Healthcare resource explorer","Generate synthetic patient → link an observation → inspect resource bundle")
value=st.sidebar.slider("Generated observation value",50,110,72)
if st.button("Generate synthetic resource bundle",type="primary"):
    store=Store()
    p=store.create({"resourceType":"Patient","name":[{"family":"Synthetic","given":["Demo"]}],"active":True})
    obs=store.create({"resourceType":"Observation","status":"final","code":{"coding":[{"system":"http://loinc.org","code":"8867-4","display":"Heart rate"}]},"subject":{"reference":"Patient/"+p["id"]},"valueQuantity":{"value":value,"unit":"beats/minute","system":"http://unitsofmeasure.org","code":"/min"}})
    rejected=False
    try: store.create({**obs,"subject":{"reference":"Patient/missing"}})
    except ValueError: rejected=True
    bundle={"resourceType":"Bundle","type":"collection","entry":[{"resource":p},{"resource":obs}]}
    st.session_state["generated"]=(p,obs,bundle,rejected)
if "generated" in st.session_state:
    st.header("Results")
    p,obs,bundle,rejected=st.session_state["generated"]
    a,b,c=st.columns(3)
    a.metric("Patients",1);b.metric("Observations",1);c.metric("Dangling reference","Rejected" if rejected else "Unexpected acceptance")
    with st.container(border=True):
        st.subheader("Resource linkage")
        a,b=st.columns(2)
        a.markdown("**Patient identifier**")
        a.code("Patient/"+p["id"],language=None)
        b.markdown("**Observation subject reference**")
        b.code(obs["subject"]["reference"],language=None)
        st.write("Reference resolves to the generated Patient." if obs["subject"]["reference"]=="Patient/"+p["id"] else "Invalid linkage.")
    tabs=st.tabs(["Patient","Observation","Bundle"])
    for tab,resource in zip(tabs,[p,obs,bundle]):
        with tab: st.json(resource)
    st.download_button("Export synthetic bundle",json.dumps(bundle,indent=2),"synthetic_bundle.json","application/json")
st.info("The separate local API can be started with python main.py. The dashboard does not send records to any external service.")

evidence_panel(extended_evaluate)
