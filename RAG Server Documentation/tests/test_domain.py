import json, sys, unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
import build_reference as b
import eval_retrieval as e
class DomainContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory=json.loads((P/'Source_Inventory.json').read_text())
        cls.chunks=e.load_chunks(P/'chunk_manifest.json')
        cls.paths={s['path'] for s in cls.inventory['sources']}
    def test_source_boundary(self):
        name=self.inventory['source_repository'].split('/')[-1]
        if name.startswith('LGIR'):
            self.assertFalse(any(f.startswith('understanding/') or f=='SPECIFICATION.md' or f=='implementation/techniques.md' for f in self.paths))
            self.assertEqual(len([c for c in self.chunks if c['source_path']=='data/criteria.json']),20)
            self.assertEqual(len([c for c in self.chunks if c['source_path']=='data/examples.json']),11)
            self.assertEqual(len([c for c in self.chunks if c['document_type']=='json_operation']),4)
        elif name.startswith('Inclusion'):
            self.assertNotIn('data/synthetic-task-observations.md',self.paths)
            self.assertFalse(any(f.startswith('scenarios/') for f in self.paths))
        else:
            self.assertEqual(sum(f.startswith('guidance/') for f in self.paths),23)
            self.assertNotIn('governance/source-review-register.json',self.paths)
    def test_record_qualifications(self):
        name=self.inventory['source_repository'].split('/')[-1]
        if name.startswith('LGIR'):
            for c in self.chunks:
                if c['source_path']=='data/criteria.json':
                    self.assertEqual(c['status'],'not_evaluated')
                    self.assertEqual(c['declared_metadata']['independently_validated'],False)
                    self.assertEqual(c['canonical_record_id'],json.loads(c['text'].rstrip(','))['id'])
                    self.assertTrue(c['structured_pointer'].startswith('/criteria/'))
                elif c['document_type']=='json_operation':
                    self.assertTrue(c['declared_metadata']['synthetic'])
                elif c['source_path']=='data/examples.json':
                    self.assertTrue(c['declared_metadata']['fictional'])
            root=next(c for c in self.chunks if c['canonical_record_id']=='LGIRS-FRAMEWORK')
            self.assertEqual(root['structured_pointer'],'')
            self.assertIn('robust_definition',json.loads(root['text']))
        elif name.startswith('Inclusion'):
            records=[c for c in self.chunks if (c['canonical_record_id'] or '').startswith('DT-')]
            self.assertEqual({c['canonical_record_id'] for c in records},{f'DT-{i:02d}' for i in range(1,41)})
            self.assertEqual(len(records),40)
            for c in records:
                for label in ('U — Unknown','P — Preference','Escalation and judgement boundary','Review and outcome evidence','```mermaid'):
                    self.assertIn(label,c['text'])
                self.assertIn(f'<a id="{c["canonical_record_id"].lower()}"></a>',c['text'])
        else:
            guides=[c for c in self.chunks if c['source_path'].startswith('guidance/')]
            self.assertTrue(all(c['canonical_record_id']==c['declared_metadata']['guide_id'] for c in guides))
            self.assertTrue(all('method_status' in c['declared_metadata'] for c in guides))
            self.assertTrue(all(c['approval_status']=='unknown' for c in guides))
if __name__=='__main__':unittest.main()
