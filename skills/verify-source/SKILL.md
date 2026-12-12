---
name: verify-source
description: 'Validate a graph node, extracted claim or translation against primary evidence. Use for document ingestion, fact checking or requests like ''Check this against the original''.'
---

# Verify a claim at its source

Identify the node, parent context, source edition and exact claim. Use the project's specialized review tool when available. Keep human approval fields untouched during assisted review.

Open the original document. Locate the printed page, section, table or annex. Compare a scan visually when OCR could change a number, negation or column. A summary or search snippet can locate a passage but cannot confirm it.

Break the claim into actor, action, modality, conditions, date, units and exceptions. Compare each to the passage in its original language. Preserve distinctions such as may versus must. Check graph edges independently. Two true nodes can still have an unsupported causal link.

Return one row per claim with ID, source locator, short supporting fragment, verdict and minimal correction. Use supported, partial, contradicted or unverifiable. Explain missing access. Prefer a narrower faithful statement over a broader inference.

For example, a requirement for new facilities above a threshold cannot support a node about all facilities. Restore both qualifiers and flag downstream edges that rely on the wider scope.
