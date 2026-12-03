from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import library_email_sources as email

class FakeFormDrafts(unittest.TestCase):
    def test_explicit_draft_has_preview_but_no_copy_or_canonical_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/'modules'
            for rel, markup in [('existing/preview.html','<section>Live</section>'),
                                ('drafts/tiles/preview.html','<section>Three choices</section>')]:
                path = src/rel
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(markup)
            email.configure_source(tmp)
            modules = email.build_email_modules_map()
            self.assertEqual({'existing'},set(modules))
            item = {'id':'heros-fakeforms','modules':['existing'],'drafts':{'tiles':'Immobilientypen'}}
            markup = email.build_email_library_html(item,modules)
            self.assertIn('Entwurf · noch nicht im E-Mail Builder verfügbar',markup)
            self.assertIn('data-email-preview-module="tiles"',markup)
            self.assertIn('Three choices',markup)
            self.assertEqual(1,markup.count('class="module-copy"'))

    def test_draft_cannot_alias_a_canonical_module(self):
        email.configure_source('/not-needed')
        with self.assertRaises(email.SyncError):
            email.build_email_library_html({'id':'x','modules':[], 'drafts':{'existing':'Draft'}},
                                           {'existing':'<section>Live</section>'})
