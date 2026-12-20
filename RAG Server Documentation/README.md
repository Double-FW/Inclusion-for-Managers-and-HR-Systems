# RAG review package — Inclusion-for-Managers-and-HR-Systems

Review-only vendor-independent knowledge snapshot for designers, service owners, researchers, programme managers and AI agents. Default production retrieval is empty. The person's goal, experience, scope and decision drive retrieval.

## Source selection

Full employment lifecycle decision trees and practical modules, methods, processes, roles, workflows, checklists, blank templates and advice-routing questions. Fictional scenarios and synthetic task observations excluded from the practical corpus; navigation pinned separately.

Preserve complete DT records, including Mermaid and equivalent text tables, unknown (U), preference or declined option (P), escalation and review. Unknown is not No; declining one route is not rejection of support. Do not infer diagnosis, capacity or capability. Do not use retrieval to decide hiring, performance, dismissal or legal entitlement. Preserve interim protection and accountable human decisions. Actual employee, applicant, health, grievance and passport records remain in approved confidential systems; never ingest them in this shared index. Advice-routing guidance is not law; distinguish jurisdictions and seek qualified advice. Fictional scenarios and synthetic observations are excluded.

Use [source selection](source_selection.json), [inventory](Source_Inventory.json), [chunk manifest](chunk_manifest.json) and [task routing](task_routing.json). The manifest lists compressed JSONL shards, counts, exact hashes and metadata gaps. Decompress the shards in listed order (standard gzip; Python library supported); use decoded text for evidence, search_text for retrieval. Index the shards or original sources, never both as independent evidence. Do not ingest governance, prompts, evaluations, routing data as independent evidence, or any linked/private sources without separate approval. A combined manual reference is intentionally omitted: upload selected original pinned sources when needed.

Read [ingestion](RAG_Ingestion_Specification.md), [metadata](Source_Metadata_Specification.md), [answer governance](RAG_Answer_Governance.md), [deployment](RAG_Deployment_Guide.md), [evaluation](RAG_Evaluation_Framework.md), [v2 evaluation](Evaluation_V2.md), [baseline](Baseline_Results.md) and [task prompts](Task_Prompts.md).

## Rebuild and check

From this folder in a full Git clone (Python 3.12):

    python -m pip install -r requirements.txt
    python build_reference.py --freshness
    python build_reference.py --check
    python chunk_sources.py --check
    python eval_retrieval.py --validate --run
    python eval_retrieval.py --questions eval_holdback.json --validate --run
    python eval_v2.py --check-floor
    python -m unittest discover -s tests

If stale, review changed and newly eligible paths; rebuild with python build_reference.py --revision HEAD then python chunk_sources.py from the committed source revision. Commit inventory, manifest, shards (including removed obsolete shards) and routes together. If source pin is no longer ancestor after merge/squash/rebase, refresh from merged default branch using reviewed PR. Do not publish stale snapshot. Scheduled/manual refresh proposes a PR, never merges or deploys it. Allow GitHub Actions to create pull requests; workflow-token PRs may require manual validation. Existing Hugging Face workflows and allowlists remain unchanged. This PR does not publish to Hugging Face; the new package is a separate local review collection.

[Repository licence](../LICENSE); linked sources and third-party material retain their own rights. No current legal verification, semantic model run, live MCP/RAG service, answer-generation or real user outcomes are established here.
