import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from funding import history, investor_index, investor_names, load_data, timeline


class FundingTests(unittest.TestCase):
    def test_swiggy(self):
        data = load_data()
        rows = data[data.startup == "Swiggy"]
        self.assertEqual(len(rows), 8)
        self.assertAlmostEqual(rows.amount.sum(), 2231.625)
        self.assertEqual(rows.amount.max(), 825)
        self.assertEqual(timeline(rows, "YS").Rounds.tolist(), [3, 3, 1, 1])
        self.assertTrue(history(rows).Date.is_monotonic_decreasing)

    def test_investors(self):
        names = [" A+B, a+b, Undisclosed investors", "A+B Capital, XYZ", "A+B"]
        index = investor_index(pd.DataFrame({"names": [investor_names(x) for x in names]}))
        self.assertEqual(index, {"A+B": [0, 2], "A+B Capital": [1], "XYZ": [1]})

    def test_views(self):
        for entry in ["data.py", "app.py"]:
            app = AppTest.from_file(str(Path(__file__).with_name(entry)), default_timeout=25).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[1].value, "2,818")
            app.sidebar.selectbox[0].select("Startup").run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[0].value, "₹2,231.625 cr")
            self.assertEqual(len(app.dataframe[-1].value), 8)
            app.sidebar.selectbox[2].select(2016).run()
            self.assertEqual(app.metric[1].value, "3")
            app.sidebar.selectbox[2].select(2020).run()
            self.assertTrue(app.info)
            app.sidebar.selectbox[2].select("All years").run()
            app.sidebar.selectbox[1].select("121Policy").run()
            self.assertEqual(app.metric[0].value, "—")
            app.sidebar.selectbox[0].select("Investors").run()
            app.radio[0].set_value("Reported funding").run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[1].value, "66")


if __name__ == "__main__":
    unittest.main()
