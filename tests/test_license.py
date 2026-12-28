from html import escape
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LicenseTest(unittest.TestCase):
    def test_license_available_offline(self):
        page = (ROOT / 'Engine/CUEFORM.html').read_text(encoding='utf-8')
        terms = (ROOT / 'LICENSE').read_text(encoding='utf-8').strip()
        help_page = page.split('<dialog id="libraryHelp"', 1)[1].split('</dialog>', 1)[0]
        legal = help_page.split('<details id="legal">', 1)[1].split('<button id="helpModel"', 1)[0]
        self.assertIn('CUEFORM Software License v1.0', terms)
        self.assertIn(escape(terms, quote=False), legal)
        self.assertNotRegex(legal, r'<(script|form|input|button|iframe|img|a)\b')
        for filename in ('CONTRIBUTING.md', 'THIRD-PARTY-NOTICES.md', 'TRADEMARKS.md'):
            self.assertTrue((ROOT / filename).is_file())
