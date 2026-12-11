import unittest
from main import Store,validate
class TestFHIR(unittest.TestCase):
    def test_create_read(self):
        s=Store();p=s.create({'resourceType':'Patient','name':[{'family':'Synthetic'}]});self.assertEqual(s.get('Patient/'+p['id']),p);self.assertEqual(s.search('Patient')['total'],1)
        o=s.create({'resourceType':'Observation','status':'final','code':{'text':'Synthetic measurement'},'subject':{'reference':'Patient/'+p['id']},'valueQuantity':{'value':1}});self.assertEqual(o['resourceType'],'Observation')
    def test_bad_resource(self):
        with self.assertRaises(ValueError): validate({'resourceType':'Unsupported'})
    def test_unknown_patient(self):
        with self.assertRaises(ValueError):Store().create({'resourceType':'Observation','status':'final','code':{'text':'demo'},'subject':{'reference':'Patient/missing'}})
