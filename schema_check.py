import json
from main import Store

def run():
    from fhir.resources.R4B.patient import Patient
    from fhir.resources.R4B.observation import Observation
    from fhir.resources.R4B.bundle import Bundle
    from pydantic import ValidationError
    store=Store()
    patient=store.create({"resourceType":"Patient","active":True,"name":[{"family":"Synthetic","given":["Demo"]}]})
    observation=store.create({"resourceType":"Observation","status":"final","code":{"coding":[{"system":"http://loinc.org","code":"8867-4","display":"Heart rate"}]},"subject":{"reference":"Patient/"+patient["id"]},"valueQuantity":{"value":72,"system":"http://unitsofmeasure.org","code":"/min","unit":"beats/minute"}})
    p=Patient.model_validate(patient);o=Observation.model_validate(observation)
    base="https://example.invalid/fhir/"
    bundle={"resourceType":"Bundle","type":"collection","entry":[{"fullUrl":base+"Patient/"+patient["id"],"resource":patient},{"fullUrl":base+"Observation/"+observation["id"],"resource":observation}]}
    b=Bundle.model_validate(bundle)
    restored=Bundle.model_validate_json(b.model_dump_json())
    invalid_rejected=False
    try:Observation.model_validate({**observation,"status":None})
    except ValidationError:invalid_rejected=True
    checks={"patient_schema":p.id==patient["id"],"observation_schema":o.id==observation["id"],"bundle_json_roundtrip":len(restored.entry)==2,"required_status_rejected":invalid_rejected,"local_subject_reference_resolves":observation["subject"]["reference"]=="Patient/"+patient["id"]}
    if not all(checks.values()):raise RuntimeError(str(checks))
    return {"standard":"FHIR R4B 4.3.0 structural model subset","checks":checks,"limitation":"Third-party Python model validation, not official HL7 validator, profile/terminology validation or FHIR server conformance. Generated records only."}
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
