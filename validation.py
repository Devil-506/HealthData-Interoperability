import json,threading,urllib.request,urllib.error
from http.server import ThreadingHTTPServer
import main

def evaluate():
    previous=main.store
    main.store=main.Store()
    server=ThreadingHTTPServer(('127.0.0.1',0),main.Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base='http://127.0.0.1:'+str(server.server_port)
    def request(path,body=None,content_type='application/json'):
        data=None if body is None else body if isinstance(body,bytes) else json.dumps(body).encode()
        req=urllib.request.Request(base+path,data=data,headers={'Content-Type':content_type})
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.loads(r.read())
        except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
    try:
        status,p=request('/Patient',{'resourceType':'Patient','name':[{'family':'Synthetic'}]})
        ref='Patient/'+p['id']
        status2,o=request('/Observation',{'resourceType':'Observation','status':'final','code':{'text':'Synthetic'},'subject':{'reference':ref}})
        cases={'patient_create':status==201,'observation_create':status2==201,'patient_read':request('/'+ref)[1]==p,'bundle_count':request('/Observation')[1]['total']==1,'unknown_resource_404':request('/Patient/missing')[0]==404,'dangling_reference_400':request('/Observation',{**o,'subject':{'reference':'Patient/missing'}})[0]==400,'wrong_content_type_415':request('/Patient',p,'text/plain')[0]==415,'oversize_413':request('/Patient',b'x'*65537)[0]==413,'nonfinite_json_400':request('/Patient',b'{"resourceType":"Patient","name":[{}],"value":NaN}')[0]==400,'invalid_json_400':request('/Patient',b'{')[0]==400}
        return {'transport':'loopback HTTP, ephemeral port','checks':cases,'all_passed':all(cases.values()),'warning':'FHIR-inspired subset only. No auth, persistence or terminology conformance. No real patient records.'}
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5);main.store=previous

if __name__=='__main__':
    import json
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
