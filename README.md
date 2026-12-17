# HealthData Interoperability

Local educational REST API for synthetic FHIR-style Patient and Observation resources.

[![Tests](https://github.com/Devil-506/HealthData-Interoperability/actions/workflows/tests.yml/badge.svg)](https://github.com/Devil-506/HealthData-Interoperability/actions/workflows/tests.yml)

## What happens when an observation points to a missing patient?

The local API rejected the dangling reference with HTTP 400. All ten loopback checks passed, including resource creation, retrieval and rejection of invalid JSON and oversized requests. The exercise covers a small subset of FHIR behavior.

[Validation results](docs/validation.json) · [Experiment code](validation.py) · [Core implementation](main.py)

![Linked synthetic Patient and Observation with a rejected dangling reference](docs/dashboard.png)

## Run the dashboard

From the repository root, use Python 3.11 or 3.12 in a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. Open the local URL printed by Streamlit and select **Generate synthetic resource bundle**. The dashboard uses synthetic inputs and needs no credentials.

## How it works

```mermaid
flowchart LR
    N0["Synthetic Patient"]
    N1["Observation reference"]
    N2["Subset validation and store"]
    N3["Bundle export"]
    N0 --> N1 --> N2 --> N3
```

Local HTTP API → subset validation → in-memory store. Supports POST/GET /Patient and /Observation, GET by ID and collection bundles. FHIR-inspired only, not conformant. No authentication, persistence, terminology validation or consent. Loopback only; do not expose or submit real records. Run directly on your PC; Docker is for isolated execution only. Example: POST /Patient with JSON {"resourceType":"Patient","name":[{"family":"Synthetic"}]} to http://127.0.0.1:8000.

## Compare your run with the published results

Open **Engineering evidence** to inspect the saved measurements. Select **Run extended validation** to calculate a fresh set under the same conditions. The table shows both runs and their signed differences. Select **Export measurements CSV** to save the comparison. Checks use 1 for pass and 0 for failure.

## Reproduce the validation

Hardened the local API with a bounded in-memory store, defensive copies, JSON content-type validation, body-size limits and non-finite JSON rejection. Exercise real loopback HTTP requests for creation, retrieval, resource linkage and invalid requests. Not full FHIR conformance or production security.

```bash
python -m unittest -v
python -m unittest dashboard_checks -v
python validation.py
```

The [saved report](docs/validation.json) comes from a local run with Python 3.12.14 on x86-64 Linux. Results can vary with hardware and library versions. The screenshot shows the interactive demo, which can use different settings from the validation script.

## FHIR R4B structural interoperability checks

Uses the third-party fhir.resources R4B Pydantic models to check a generated Patient, Observation and collection Bundle, test required-field rejection and JSON round-trip. Run pip install -r requirements-schema.txt then python schema_check.py. References: https://hl7.org/fhir/R4B/bundle.html and https://pypi.org/project/fhir.resources/. This is structural validation only, not full conformance, terminology or clinical validation.

## Scope and development

This educational prototype was developed with AI assistance. It has no clinical validation and should never guide patient care or safety-critical decisions. See the [security notes](SECURITY.md).

To run the dashboard in Docker, build with `docker build -f Dockerfile.dashboard -t medtech-dashboard .` and start with `docker run --rm -p 127.0.0.1:8501:8501 medtech-dashboard`. Open http://127.0.0.1:8501.
