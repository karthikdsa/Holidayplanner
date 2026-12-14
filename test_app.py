import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from utils.data_processing import estimates
from utils.llm_agent import answer


class TestGuide(unittest.TestCase):
    def test_passes(self):
        self.assertEqual(estimates(["zoo", "safari", "midway"], 2, 1)["Zoo 2-Visit + extras"], 487)
        prices = estimates(["sea", "zoo", "safari", "midway", "birch", "pass"], 1, 1)
        self.assertEqual(prices["CityPASS + extras"], 322 + 146 + 109)

    @patch("utils.llm_agent.OpenAI")
    def test_agent(self, api):
        params = ([{"role": "user", "content": "Free stops"}], "dummy", "Couples", 3, "All", {})
        create = api.return_value.__enter__.return_value.responses.create
        create.return_value.output_text = "Guide response"
        self.assertEqual(answer(*params), "Guide response")
        self.assertIn("Couples", create.call_args.kwargs["instructions"])
        create.side_effect = RuntimeError("dummy")
        self.assertIn("Coronado", answer(*params))

    def test_ui(self):
        app = AppTest.from_file("app.py", default_timeout=45).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.tabs), 5)
        app.checkbox(key="ticket_zoo").check()
        app.checkbox(key="ticket_safari").check().run()
        self.assertEqual(app.metric[1].value, "$260.00")
        app.selectbox(key="target").set_value(3).run()
        for name in ["San Diego Zoo", "Dosa Studio", "Belmont Park"]:
            app.button(key="add_" + name).click().run()
        self.assertEqual(len(app.session_state["plan"]), 3)
        self.assertEqual(app.session_state["plan"]["Dosa Studio"][0], 3)
        app.sidebar.radio[0].set_value("1-Day").run()
        self.assertTrue(app.warning)
        self.assertEqual(app.session_state["target"], 1)
        app.selectbox(key="move_Dosa Studio_3_1").set_value(1).run()
        self.assertEqual(app.session_state["plan"]["Dosa Studio"][0], 1)
        app.button(key="remove_Belmont Park").click().run()
        self.assertEqual(len(app.session_state["plan"]), 2)
        app.sidebar.selectbox[1].set_value("Vegetarian/Vegan").run()
        app.multiselect[0].set_value(["Indian & South Asian"]).run()
        self.assertFalse(any(b.key == "add_Fish Guts" for b in app.button))
        next(b for b in app.button if b.label == "Plan my trip").click().run()
        self.assertIn("Day 1", app.session_state["history"][-1]["content"])
        app.chat_input[0].set_value("rain").run()
        self.assertIn("Birch", app.session_state["history"][-1]["content"])
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()


