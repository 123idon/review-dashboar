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
            self.assertNotIn("holiday_daily", out)
            self.assertEqual(out["missing"], ["set_orders", "repurchase_month", "kosis_online_food", "daily_all"])

    async def test_gzip_etag_and_reload_on_change(self):
        import gzip
        from starlette.requests import Request
        def req(h):
            return Request({"type": "http", "method": "GET", "path": "/", "headers": [(k.encode(), v.encode()) for k, v in h.items()]})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = root / "coupon_perf.csv"
            f.write_text("code\n1\n", encoding="utf-8")
            with patch.object(main, "SALES_DIR", root):
                r = await main.sales_data(req({"accept-encoding": "gzip"}))
                self.assertEqual(r.headers["content-encoding"], "gzip")
                self.assertEqual(json.loads(gzip.decompress(r.body))["coupon_perf"], [{"code": "1"}])
                etag = r.headers["etag"]
                self.assertEqual((await main.sales_data(req({"if-none-match": etag}))).status_code, 304)
                f.write_text("code\n1\n2\n", encoding="utf-8")
                r2 = await main.sales_data(req({}))
                self.assertNotEqual(r2.headers["etag"], etag)
                self.assertEqual(len(json.loads(r2.body)["coupon_perf"]), 2)


if __name__ == "__main__":
    unittest.main()
