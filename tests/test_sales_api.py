import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import main


class SalesApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_reads_real_csv_and_reports_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "coupon_perf.csv").write_text("﻿code,coupon,used_members\n441,쿠폰,5113\n", encoding="utf-8")
            with patch.object(main, "SALES_DIR", root):
                out = json.loads((await main.sales_data()).body)
            self.assertEqual(out["coupon_perf"], [{"code": "441", "coupon": "쿠폰", "used_members": "5113"}])
            self.assertIsNone(out["holiday_daily"])
            self.assertEqual(out["missing"], ["holiday_daily", "set_orders", "repurchase_month", "kosis_online_food", "daily_all"])


if __name__ == "__main__":
    unittest.main()
