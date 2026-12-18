import http.client
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
import main

class WireContract(unittest.TestCase):
    def setUp(self):
        self.store=main.Store()
        self.patch=patch.object(main,'store',self.store);self.patch.start();self.addCleanup(self.patch.stop)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),main.Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.thread.join,3);self.addCleanup(self.server.shutdown)
    def post(self,body):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        try:
            c.request('POST','/Patient',body,{'Content-Type':'application/fhir+json'})
            r=c.getresponse();r.read();return r.status
        finally:c.close()
    def test_overflow_not_committed(self):
        self.assertEqual(self.post('{"resourceType":"Patient","name":[{"family":"Synthetic"}],"extension":[{"valueDecimal":1e309}]}'),400)
        self.assertEqual(self.store.search('Patient')['total'],0)
    def test_duplicate_not_committed(self):
        self.assertEqual(self.post('{"resourceType":"Observation","resourceType":"Patient","name":[{}]}'),400)
        self.assertEqual(self.store.search('Patient')['total'],0)
    def test_direct_nonfinite_not_committed(self):
        with self.assertRaises(ValueError):self.store.create({'resourceType':'Patient','name':[{}],'x':float('inf')})
        self.assertEqual(self.store.search('Patient')['total'],0)
    def test_valid_still_accepted(self):
        self.assertEqual(self.post('{"resourceType":"Patient","name":[{"family":"Synthetic"}]}'),201)
        self.assertEqual(self.store.search('Patient')['total'],1)
