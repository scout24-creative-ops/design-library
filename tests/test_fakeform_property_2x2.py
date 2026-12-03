"""Checks that the published draft uses the email-table shape, not a CSS grid."""
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
class DraftParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row=None
        self.rows=[]
        self.inside=False
        self.images=[]
        self.links=[]
        self.outlook_width=False
    def handle_comment(self, data):
        if '[if mso]' in data and 'width="396"' in data:
            self.outlook_width=True
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='div' and 'data-email-preview-module' in a:
            self.inside=a['data-email-preview-module']=='property-tiles-2x2'
        if not self.inside: return
        if tag=='tr' and a.get('class')=='ff-draft-2x2-row':
            self.row=[]
            self.rows.append(self.row)
        if tag=='td' and a.get('class')=='ff-draft-2x2-slot':
            self.row.append(a['width'])
        if tag=='img': self.images.append(a['src'])
        if tag=='a': self.links.append(a.get('href'))
    def handle_endtag(self, tag):
        if tag=='div' and self.inside: self.inside=False

class PropertyDraft(unittest.TestCase):
    def test_registered_only_as_draft_and_email_table_geometry(self):
        data=json.loads((ROOT/'content-data.js').read_text().split('window.designLibraryData = ',1)[1].strip().removesuffix(';'))
        items=data['sections']['email']['items']
        item=next(i for i in items if i['id']=='heros-fakeforms')
        key='property-tiles-2x2'
        self.assertIn(key,item.get('drafts',{}))
        self.assertNotIn(key,{m for i in items for m in i.get('modules',[])})
        markup=item['libraryHtml']
        self.assertNotIn(f'data-module="{key}"',markup)
        parser=DraftParser()
        parser.feed(markup)
        self.assertTrue(parser.outlook_width)
        self.assertEqual([['48.5%','48.5%']]*2,parser.rows)
        self.assertEqual(4,len(parser.images))
        self.assertEqual(parser.images[1],parser.images[3])
        self.assertTrue(all(i.startswith('data:image/png;base64,') for i in parser.images))
        self.assertEqual([None]*4,parser.links)
