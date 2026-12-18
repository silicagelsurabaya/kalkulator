"""Paritas kalkulator JS (sg-kalkulator.js) vs PHP (kalkulator-desiccanto-v2.4.0.php).

Fixture tests/fixtures/kalkulator_cases.json direkam dari PHP asli (sg_v23_calculate +
sg_v23_result_html) sehingga tes ini tidak butuh PHP saat berjalan di GitHub Actions.
File ini dipakai di dua tempat: repo kalkulator (sg-kalkulator.js di root, tanpa file
PHP — tes struktural snippet otomatis di-skip) dan repo llms-generator
(sg-kalkulator.js di calculator/, snippet PHP ada di root).
"""
import json
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS = os.path.join(ROOT, "tests", "kalkulator_parity_harness.mjs")
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "kalkulator_cases.json")
CALC_JS = next(
    (
        p
        for p in (
            os.path.join(ROOT, "calculator", "sg-kalkulator.js"),
            os.path.join(ROOT, "sg-kalkulator.js"),
        )
        if os.path.exists(p)
    ),
    os.path.join(ROOT, "sg-kalkulator.js"),
)
PHP_V240 = os.path.join(ROOT, "kalkulator-desiccanto-v2.4.0.php")


class KalkulatorParityTest(unittest.TestCase):
    def test_fixture_lengkap(self):
        with open(FIXTURE, encoding="utf-8") as fh:
            fixture = json.load(fh)
        self.assertGreaterEqual(len(fixture["cases"]), 12)
        self.assertEqual(len(fixture["data"]["commodities"]), 18)
        self.assertEqual(len(fixture["data"]["materials"]), 4)
        for name, item in fixture["expected"].items():
            self.assertIn("calc", item, name)
            self.assertIn("html", item, name)

    def test_paritas_js_php(self):
        if not os.path.exists(CALC_JS):
            self.skipTest("sg-kalkulator.js tidak ada")
        runtime = shutil.which("bun") or shutil.which("node")
        if not runtime:
            self.skipTest("bun/node tidak tersedia")
        proc = subprocess.run(
            [runtime, HARNESS, FIXTURE], cwd=ROOT, capture_output=True, text=True, timeout=60
        )
        try:
            result = json.loads(proc.stdout)
        except ValueError:
            self.fail("Harness JS gagal: %s %s" % (proc.stdout[-500:], proc.stderr[-500:]))
        self.assertEqual(result["failures"], [], "Selisih JS vs PHP:\n" + "\n".join(result["failures"][:10]))
        self.assertEqual(proc.returncode, 0)
        self.assertGreaterEqual(result["total"], 13)


class KalkulatorSnippetV240Test(unittest.TestCase):
    """Pemeriksaan struktural snippet PHP v2.4.0 (tanpa butuh PHP CLI)."""

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(PHP_V240):
            raise unittest.SkipTest("kalkulator-desiccanto-v2.4.0.php tidak ada di repo ini")
        with open(PHP_V240, encoding="utf-8") as fh:
            cls.php = fh.read()
        with open(CALC_JS, encoding="utf-8") as fh:
            cls.js = fh.read()

    def test_logika_js_tidak_lagi_inline_di_php(self):
        self.assertNotIn('id="sg23-script"', self.php)
        self.assertNotIn("function sg_v23_script(", self.php)
        # Tidak ada perhitungan yang dipindah keluar dari PHP fallback.
        self.assertIn("function sg_v23_calculate()", self.php)
        self.assertIn("function sg_v23_result_html(", self.php)

    def test_enqueue_cdn_github(self):
        self.assertIn("wp_enqueue_script(", self.php)
        self.assertIn(
            "https://cdn.jsdelivr.net/gh/silicagelsurabaya/kalkulator@main/sg-kalkulator.js",
            self.php,
        )
        self.assertNotIn("llms-generator@main/calculator", self.php)
        self.assertIn("'sg23-kalkulator'", self.php)
        self.assertIn("'strategy' => 'defer'", self.php)
        self.assertIn("'in_footer' => true", self.php)
        # LiteSpeed Delay JS tidak boleh menunda script kalkulator.
        self.assertIn("data-no-defer=\"1\"", self.php)
        self.assertIn("add_filter('script_loader_tag', 'sg_v23_script_tag'", self.php)

    def test_data_json_dan_nonce_tetap_ada(self):
        self.assertIn('<script type="application/json" data-sg23-data>', self.php)
        self.assertIn("wp_json_encode($payload, JSON_HEX_TAG", self.php)
        self.assertIn("wp_nonce_field('sg23_calculate', 'sg23_nonce')", self.php)
        self.assertIn("wp_verify_nonce($nonce, 'sg23_calculate')", self.php)
        self.assertIn('<form method="post"', self.php)
        self.assertIn("add_shortcode('kalkulator_desiccanto_v23', 'sg_v23_render_full')", self.php)

    def test_markup_dan_selector_ui_js(self):
        for attr in (
            "data-sg23-root", "data-sg23-form", "data-sg23-product-input", "data-sg23-silica-fields",
            "data-sg23-masterdry-fields", "data-sg23-detail-title", "data-sg23-category",
            "data-sg23-commodity", "data-sg23-dimensions", "data-sg23-volume", "data-sg23-group",
        ):
            self.assertIn(attr, self.php, attr)
        for sel in (
            ".sg23-calculator[data-sg23-root]", "script[data-sg23-data]", "[data-sg23-form]",
            ".sg23-output-panel", "#sg23-result", "data-sg23-ready", "form.noValidate = true",
        ):
            self.assertIn(sel, self.js, sel)
        # Kunci data yang dipakai JS harus sama dengan yang dikirim PHP.
        for key in ("commodities", "materials", "category", "label", "wvtr"):
            self.assertIn(key, self.js, key)


if __name__ == "__main__":
    unittest.main()
