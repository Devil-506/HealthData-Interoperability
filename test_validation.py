import unittest
from validation import evaluate
from main import Store
class TestAPIIntegration(unittest.TestCase):
    def test_http_contract(self):
        r=evaluate();self.assertTrue(r['all_passed'],r['checks'])
    def test_store_isolation_and_capacity(self):
        s=Store(max_records=1);source={'resourceType':'Patient','name':[{'family':'Synthetic'}]}
        p=s.create(source);source['name'][0]['family']='Changed';p['name'][0]['family']='Also changed'
        self.assertEqual(s.get('Patient/'+p['id'])['name'][0]['family'],'Synthetic')
        with self.assertRaises(ValueError):s.create(source)
