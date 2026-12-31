---
title: "USAi catalog data review — December 2026"
description: "Record supplied model metadata, pricing limitations, and intentional USAi retirements."
status: draft
tier: 2
last_updated: "2026-12-31"
related_files:
  - integrations/providers/usai/catalog.json
  - integrations/providers/usai/catalog.schema.json
  - integrations/providers/usai/tests/catalog-data-review.test.mjs
---

# USAi catalog data review — December 2026

## Source

Supplied by the requesting maintainer on December 31, 2026; not independently
verified against provider documentation or USAi billing. Prices are USD per
million tokens. Unknown fields are absent, not zero. See [catalog.json](catalog.json).

The supplied USAi catalog records show both models as **Active**, with chat
capability and a total context budget (input + output) of **1,000,000 tokens**:

| Model | Bedrock inference profile | Record updated (UTC, December 31, 2026) |
| --- | --- | --- |
| `claude-sonnet-5.6` | `inference-profile/us.anthropic.claude-sonnet-5-6` | 18:16 |
| `claude-opus-5.6` | `inference-profile/us.anthropic.claude-opus-5-6` | 18:11 |

Their retained prices below come from these USAi records, not inferred global
rates. Maximum output and cache pricing were not supplied and remain absent.

## Retained pricing

| Model | Deployment | Input | Output | Cache read | Cache write (5m) |
| --- | --- | ---: | ---: | ---: | ---: |
| `gemini-4-carbon` | Vertex AI | 4.00 | 20.00 | 0.20 | Unknown |
| `gemini-4-neon` | Vertex AI | 3.00 | 15.00 | 0.15 | Unknown |
| `gemini-4-hydrogen` | Vertex AI | 1.50 | 7.50 | 0.075 | Unknown |
| `gemini-helium` | Vertex AI | 1.50 | 7.50 | Unknown | Unknown |
| `claude-opus-5.5` | Bedrock US regional | 4.40 | 22.00 | 0.22 | 5.50 |
| `claude-sonnet-5.6` | USAi Bedrock US inference profile | 2.20 | 11.00 | Unknown | Unknown |
| `claude-opus-5.6` | USAi Bedrock US inference profile | 4.40 | 22.00 | Unknown | Unknown |
| `gpt-6-luna` | Azure US Data Zone Standard, short context | 0.11 | 0.55 | Unknown | Unknown |

Bedrock prices include the supplied 1.1x regional surcharge. Luna's inherited
cache and long-context rates were removed because they were not confirmed for
the supplied Azure schedule. Partial pricing is not a complete billing schedule.

## Omitted Haiku pricing

| `claude-haiku-5.5` prompt size | Input | Output | Cache read | Cache write (5m) |
| --- | ---: | ---: | ---: | ---: |
| ≤100K | 0.11 | 0.55 | 0.011 | 0.1375 |
| >100K | 0.55 | 2.75 | 0.055 | 0.6875 |

These supplied Bedrock US-regional rates are omitted from the catalog because
the schema cannot represent the 100K threshold. Do not map it to
`costAbove200kContext`. Batch and separate one-hour cache-write rates are also
outside this change.

## Limits and retirements

- The four Gemini models above use supplied context/output limits of
  1,000,000/65,536. The context differs from upstream 1,048,576 metadata and still
  needs deployment confirmation. Extended long decodes are not assumed enabled.
- Opus and Haiku 5.5 use supplied limits of 1,000,000/128,000; Luna uses
  1,050,000/128,000. Sonnet and Opus 5.6 use the USAi context budgets recorded
  above. Argon metadata remains unknown.
- The maintainer confirmed `gemini-2.5-flash` and `gemini-2.5-flash-lite` are
  retired from USAi; their removal is intentional. Users must reselect an
  available model for affected roles in canonical OpenCode configuration before
  refreshing. Otherwise refresh fails with `dangling <role> default` without
  rewriting their configuration. Regression tests cover failure and reselection.
- Stable users still need a Quickstart pin update, kit refresh, and agent restart
  to receive a new Patterns release; merging the catalog alone does not deliver it.
