# Source Policy Specification

## Purpose
Define which information sources are admissible and how source quality is governed.

## Inclusion criteria
A source may be included if it is:
- publicly accessible and legally collectible
- relevant to crypto market-moving information
- attributable (clear publisher identity or account ownership)
- stable enough for deterministic ingestion

## Exclusion criteria
Exclude sources that are:
- unverifiable spam/fabrication channels
- primarily paywalled where lawful ingestion is unclear
- prohibited by terms/law for collection in this context
- unstable mirrors without canonical identity

## Credibility and originality
- Prefer primary/original disclosures over secondary summaries.
- Track source credibility tier explicitly.
- Distinguish original report vs aggregator repost.

## Source classes and treatment
1. Official announcements (projects, foundations, regulators, exchanges)
   - High provenance value; monitor for edits/retractions.
2. Professional news outlets
   - Include with attribution and publication metadata.
3. Aggregators
   - Allowed only with linkage to original source when possible.
4. Social content
   - Include verified/official accounts first; unverified accounts require policy tags.

## Duplicate handling policy
- Do not discard duplicates at ingestion; preserve as separate RawDocuments.
- Deduplicate/cluster at event layer with full provenance retention.

## Legal and ethical constraints
- Respect robots/ToS and jurisdictional constraints where applicable.
- Do not bypass access controls.
- Preserve audit trail of retrieval method.
