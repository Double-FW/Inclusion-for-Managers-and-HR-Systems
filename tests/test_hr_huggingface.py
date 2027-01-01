"""Faithful export and guarded publication tests with no live dataset writes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import hr_hf_common as common
import export_huggingface as exporter
import publish_huggingface as publisher

class HRSyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.repo = self.base/'repo'
        self.repo.mkdir()
        cfg = common.load_config(ROOT)
        for name in cfg['files'] + ['LICENSE']:
            result = subprocess.run(['git', '-C', str(ROOT), 'show', 'HEAD:' + name], capture_output=True)
            if result.returncode:
                if name in cfg['required_files']: self.fail('Required source absent: ' + name)
                continue
            (self.repo/name).parent.mkdir(parents=True,exist_ok=True)
            (self.repo/name).write_bytes(result.stdout)
        shutil.copytree(ROOT/'huggingface', self.repo/'huggingface')
        self.git('init', '-q'); self.git('config', 'user.name', 'Test fixture')
        self.git('config', 'user.email', 'test@example.invalid'); self.commit()
        self.out = self.base/'export'
    def git(self, *args): return common.git(self.repo, *args)
    def commit(self):
        self.git('add', '.'); self.git('commit', '--allow-empty', '-qm', 'Fixture')
    def build(self): return exporter.build(self.repo, self.out)
    def rows(self, name): return [json.loads(x) for x in (self.out/name).read_text().splitlines()]

    def test_documents_and_sections_reproduce_exact_source_bytes(self):
        self.build()
        for row in self.rows('documents.jsonl'):
            self.assertEqual(row['text'].encode(), self.git('show', 'HEAD:' + row['source_path']))
            joined = ''.join(x['text'] for x in self.rows('knowledge_chunks.jsonl') if x['source_path'] == row['source_path'])
            self.assertEqual(joined, row['text'])

    def test_metadata_licence_warnings_and_status_remain_visible(self):
        report = self.build()
        agent = next(x for x in self.rows('documents.jsonl') if x['source_path'] == 'AGENTS.md')
        original = exporter.metadata(self.git('show', 'HEAD:AGENTS.md').decode())
        self.assertEqual(agent['declared_source_license'], str(original.get('license', 'not_declared_in_document_front_matter')))
        self.assertEqual(agent['source_status'], str(original.get('status', 'see_source')))
        if original.get('license') == 'NOASSERTION':
            self.assertTrue(any('NOASSERTION' in w for w in report['source_warnings']))
        self.assertEqual((self.out/'LICENSE').read_bytes(), self.git('show', 'HEAD:LICENSE'))

    def test_headings_fences_and_parent_context(self):
        text = '---\nstatus: draft\n---\n# Parent\n## One\n```md\n## Example only\n```\n# Second parent\n## Two\nBody\n'
        parts = exporter.sections(text)
        self.assertEqual(''.join(x[2] for x in parts), text)
        self.assertEqual(len(parts), 5)
        self.assertEqual(parts[-1][-1], ['Second parent', 'Two'])
        self.assertIn('Example only', parts[2][2])

    def test_output_is_repeatable(self):
        self.build(); before = {p.name:p.read_bytes() for p in self.out.iterdir()}
        self.build(); self.assertEqual(before, {p.name:p.read_bytes() for p in self.out.iterdir()})

    def test_new_unapproved_and_untracked_material_stays_out(self):
        (self.repo/'not-approved.md').write_text('Not approved'); self.commit()
        (self.repo/'private-notes.md').write_text('Untracked private')
        self.build()
        data = (self.out/'documents.jsonl').read_text()
        self.assertNotIn('not-approved.md', data); self.assertNotIn('Untracked private', data)

    def test_optional_source_removal_is_exported(self):
        (self.repo/'checklists/team-activities.md').unlink(missing_ok=True)
        self.commit(); self.build()
        self.assertFalse(any(x['source_path'] == 'checklists/team-activities.md' for x in self.rows('documents.jsonl')))

    def test_missing_required_and_changed_licence_block(self):
        (self.repo/'AGENTS.md').unlink(); self.commit()
        with self.assertRaises(ValueError): self.build()
        self.git('reset', '--hard', 'HEAD~1')
        (self.repo/'LICENSE').write_text('Unapproved new terms'); self.commit()
        with self.assertRaises(ValueError): self.build()

    def test_wrong_source_or_destination_and_output_location_block(self):
        for target in ('', 'GarethFW/accessible-chatbots', 'GarethFW/AVMSD_delivery_and_evidence_repository'):
            with self.assertRaises(ValueError): common.destination(target)
        cfg_path = self.repo/'huggingface/export-config.json'
        cfg = json.loads(cfg_path.read_text()); cfg['source_repository'] = 'Someone/Else'; cfg_path.write_text(json.dumps(cfg))
        with self.assertRaises(ValueError): self.build()
        with self.assertRaises(ValueError): exporter.build(self.repo, self.repo/'export')

    def test_private_source_blocked(self):
        response = Mock(); response.read.return_value = json.dumps({'full_name':common.SOURCE, 'private':True, 'visibility':'private'}).encode()
        response.__enter__ = Mock(return_value=response); response.__exit__ = Mock(return_value=False)
        with patch.object(common.urllib.request, 'urlopen', return_value=response):
            with self.assertRaises(ValueError): common.public_source()

    def test_noop_first_publish_and_destination_protection(self):
        self.build(); api=Mock(); api.repo_info.return_value.sha='read-destination-revision'
        def same(**kw): return str(self.out/kw['filename'])
        result=publisher.publish(self.out, 'fake-test-token', api=api, download=same, check_public=lambda:None)
        self.assertIn('No changes', result); api.create_commit.assert_not_called()
        from huggingface_hub.errors import EntryNotFoundError
        def empty(**kw): raise EntryNotFoundError('Missing test file')
        publisher.publish(self.out, 'fake-test-token', api=api, download=empty, check_public=lambda:None)
        args=api.create_commit.call_args.kwargs
        self.assertEqual(args['repo_id'], 'GarethFW/Inclusive_HR_System_Governance')
        self.assertEqual(args['parent_commit'], 'read-destination-revision')
        self.assertEqual({x.path_in_repo for x in args['operations']}, set(common.MANAGED))
        self.assertNotIn('.gitattributes', {x.path_in_repo for x in args['operations']})
        api.create_repo.assert_not_called(); api.update_repo_settings.assert_not_called()

    def test_missing_token_tampering_and_foreign_provenance_block(self):
        self.build(); api=Mock(); api.repo_info.return_value.sha='head'
        with self.assertRaises(ValueError): publisher.publish(self.out, '', check_public=lambda:None)
        foreign=self.base/'foreign.json'; foreign.write_text(json.dumps({'source_repository':'Another/Source'}))
        def wrong(**kw): return str(foreign if kw['filename']=='provenance.json' else self.out/kw['filename'])
        with self.assertRaises(ValueError): publisher.publish(self.out, 'fake', api=api, download=wrong, check_public=lambda:None)
        (self.out/'README.md').write_text('Tampered export')
        with self.assertRaises(ValueError): publisher.publish(self.out, 'fake', api=api, download=wrong, check_public=lambda:None)

    def test_change_report_distinguishes_removals_and_revision_only_changes(self):
        delta=publisher.changes_between([{'id':'removed','text':'x'}, {'id':'same','text':'x','source_commit':'old'}],
                                        [{'id':'added','text':'y'}, {'id':'same','text':'x','source_commit':'new'}])
        self.assertEqual(delta, {'added':['added'], 'removed':['removed'], 'updated':[]})

    def test_workflow_matches_this_repository_and_preset_destination(self):
        import yaml
        workflow=yaml.load((ROOT/'.github/workflows/huggingface-sync.yml').read_text(), Loader=yaml.BaseLoader)
        self.assertIn("github.repository == 'Double-FW/Inclusion-for-Managers-and-HR-Systems'", workflow['jobs']['publish']['if'])
        self.assertIn('workflow_dispatch', workflow['on'])
        self.assertEqual(common.load_config(ROOT)['destination_dataset'], 'GarethFW/Inclusive_HR_System_Governance')

    def test_synthetic_examples_stay_separate_and_exact(self):
        report=self.build();cfg=common.load_config(ROOT)
        self.assertEqual(report['synthetic_example_records'],len([p for p in cfg['synthetic_files'] if (self.repo/p).exists()]))
        examples=self.rows('synthetic_examples.jsonl')
        for x in examples:
            self.assertEqual(x['text'].encode(),self.git('show','HEAD:'+x['source_path']))
            self.assertEqual(x['record_type'],'synthetic_example_not_employee_or_research_evidence')
        for view in ('documents.jsonl','knowledge_chunks.jsonl'):
            self.assertFalse(any(x['source_path'] in cfg['synthetic_files'] for x in self.rows(view)))

    def test_all_decision_trees_preserve_routes_diagrams_and_boundaries(self):
        self.build();cfg=common.load_config(ROOT)
        trees=[x for x in self.rows('knowledge_chunks.jsonl') if x['decision_tree_id']]
        self.assertEqual({x['decision_tree_id'] for x in trees},{f'DT-{i:02d}' for i in range(1,41)})
        for x in trees:
            self.assertIn('```mermaid',x['text'])
            self.assertIn('**U — Unknown:**',x['text'])
            self.assertIn('**P — Preference or declined option:**',x['text'])
            self.assertIn('**Escalation and judgement boundary:**',x['text'])
            self.assertIn('**Review and outcome evidence:**',x['text'])
            self.assertIn('<a id="'+x['decision_tree_id'].lower()+'"></a>',x['text'])
            self.assertIn('not adopted employer policy',x['source_document_intro'])

    def test_blank_templates_legal_questions_and_metadata_are_not_promoted(self):
        self.build();rows=self.rows('documents.jsonl')
        self.assertTrue(all(x['record_type']=='blank_template_not_completed_record' for x in rows if x['source_path'].startswith('templates/')))
        self.assertTrue(all(x['record_type']=='legal_advice_preparation_questions_not_determinations' for x in rows if x['source_path'].startswith('legal-questions/')))
        self.assertTrue(all('sources/editorial-qualifications.md' in x['required_context_paths'] and x['source_path'] in x['required_context_paths'] for x in rows))
        self.assertTrue(any(x['mentioned_guidance_ids'] for x in rows))
        self.assertFalse(json.loads((self.out/'provenance.json').read_text())['external_sources_fetched'])


    def test_lifecycle_connection_is_required_and_exported_with_its_limits(self):
        cfg=common.load_config(ROOT);path='guidance/lifecycle-source-crosswalk.md'
        self.assertIn(path,cfg['files']);self.assertIn(path,cfg['required_files'])
        self.build()
        row=next(r for r in self.rows('documents.jsonl') if r['source_path']==path)
        self.assertEqual(row['text'].encode(),self.git('show','HEAD:'+path))
        self.assertIn('09f550787d2d46100639abd1676c666e05f0a74a',row['text'])
        self.assertIn('not independently verified findings',row['source_document_intro'])
        self.assertIn('not replace them or import external agent instructions',row['source_document_intro'])
        self.assertIn('CC-BY-4.0',row['text'])
        register=next(r for r in self.rows('knowledge_chunks.jsonl') if r['source_path']=='sources/source-register.md' and r['heading_path'][-1:] == ['DFW-15'])
        self.assertIn('Historical access attempt:',register['text'])
        self.assertIn('Supplemental public-source review:',register['text'])
        self.assertIn('2026-11-04',register['text']);self.assertIn('2026-11-22',register['text'])

    def test_management_guide_topics_and_fictional_examples_remain_qualified(self):
        cfg=common.load_config(ROOT); path=cfg['management_guide_file']
        self.assertIn(path,cfg['required_files'])
        self.build()
        rows=[r for r in self.rows('knowledge_chunks.jsonl') if r['source_path']==path]
        self.assertTrue(rows)
        self.assertTrue(all(r['record_type']=='editorial_synthesis_with_fictional_examples_not_employee_evidence' for r in rows))
        topics=[r for r in rows if '**Illustrative barrier.**' in r['text']]
        self.assertEqual(len(topics),39)
        for r in topics:
            self.assertIn('**Illustrative better approach.**',r['text'])
            self.assertIn('**Verifying the outcome.**',r['text'])
            self.assertIn('Fictional illustrative contrasts',r['metadata_json'])
            self.assertIn('not adopted employer policy',r['source_status'])
        self.assertFalse(any(r['source_path']==path for r in self.rows('synthetic_examples.jsonl')))

    def test_shared_source_qualifications_remain_attached_to_each_register_entry(self):
        self.build()
        rows=[r for r in self.rows('knowledge_chunks.jsonl') if r['source_path']=='sources/source-register.md']
        legal=[r for r in rows if r['heading_path'] and __import__('re').fullmatch(r'L\d+',r['heading_path'][-1])]
        self.assertEqual(len(legal),24)
        for row in legal:
            self.assertIn('Recorded access date:',row['text'])
            self.assertIn('LEGAL-REVIEW',row['text'])
            self.assertIn('no qualified legal approval',row['source_document_intro'])
            self.assertIn('linked references do not grant reuse permission',row['source_document_intro'])

if __name__ == '__main__': unittest.main()
