import unittest
from streamlit.testing.v1 import AppTest
class TestDashboard(unittest.TestCase):
    def test_start_and_primary_action(self):
        app=AppTest.from_file("dashboard.py",default_timeout=120).run()
        self.assertFalse(app.exception)
        app.button[0].click().run(timeout=120)
        self.assertFalse(app.exception)
        self.assertIn("Results",[h.value for h in app.header])
