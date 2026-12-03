from pathlib import Path
import json
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
class ContentFactoryCollection(unittest.TestCase):
    def test_flat_order_and_existing_preview_references(self):
        data=json.loads((ROOT/'content-data.js').read_text().split('window.designLibraryData = ',1)[1].strip().removesuffix(';'))
        entries=data['sections']['email']['items']
        item=next(i for i in entries if i['id']=='content-factory')
        expected=['logo-centered','cf-hero-header','cf-hero-image','fakeform-postcode-no-headline',
                  'hero-fakeform-four-buttons','property-tiles','property-tiles-2x2',
                  'steps-3col','benefits-3col','cf-signature','footer']
        html=item['libraryHtml']
        self.assertEqual(expected,re.findall(r'data-email-preview-module="([^"]+)"',html))
        self.assertNotIn('module-copy',html)
        self.assertNotIn('modules',item)
        self.assertEqual(5,html.count('noch nicht im E-Mail Builder verfügbar'))
        for id in ('cf-hero-header','cf-hero-image','cf-signature'):
            self.assertIn(id,item['drafts'])
        self.assertRegex(html,r'Eyebrow[\s\S]+Subline')
        self.assertIn('anna@example.com',html)
        self.assertIn('Bild oder GIF',html)
