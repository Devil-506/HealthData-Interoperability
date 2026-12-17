import unittest
from streamlit.testing.v1 import AppTest
class TestDashboard(unittest.TestCase):
    def test_start_and_primary_action(self):
        app=AppTest.from_file("dashboard.py",default_timeout=120).run()
        self.assertFalse(app.exception)
        app.button[0].click().run(timeout=120)
        self.assertFalse(app.exception)
        self.assertIn("Results",[h.value for h in app.header])
    def test_extended_validation(self):
        app=AppTest.from_file("dashboard.py",default_timeout=120).run()
        next(b for b in app.button if b.label=="Run extended validation").click().run(timeout=120)
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state["validation_report"])

    def test_comparison(self):
        import json
        from pathlib import Path
        from portfolio_ui import comparison
        report = json.loads(Path("docs/validation.json").read_text())
        self.assertFalse(comparison(report).empty)
        self.assertNotIn("Difference", comparison(report))
        self.assertTrue((comparison(report, report)["Difference"] == 0).all())
