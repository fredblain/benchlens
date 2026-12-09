# Data model

<!-- Generated from landscape/schema.py by `uv run landscape reference`. Do not edit. -->

Every entity the pipeline reads, with its fields. Unknown fields are rejected. An `id` is
lowercase letters, digits, dots and hyphens. `uv run landscape validate` applies these rules.

## Family

In: data/families.yaml.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `name` | text | required |  | Display name |
| `description` | text | required |  | The kind of task in this family (D3a) |
| `why` | text | required | length ≥ 1 | Why it is a separate kind of task (P7.6) |
| `axis_order` | int | required |  | Position of the radar axis; unique |
| `on_radar` | bool | `true` |  | Whether the family is an axis on the radar |

Rules:

- Ids are unique within the file.

## Benchmark

In: data/benchmarks.yaml.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `name` | text | required |  | Display name |
| `family` | id | required |  | The one family it belongs to (D3b) |
| `version` | text | required |  | Version as results name it |
| `task_count` | int | empty | ≥ 1 | Number of tasks |
| `languages` | list of text | empty |  | Programming languages of the tasks |
| `grading` | `tests` / `rubric` / `llm-judge` / `competition-metric` | required |  | How a task is judged |
| `status` | `active` / `saturating` / `archived` | required |  | Only active benchmarks count towards family scores (D3c) |
| `successor_of` | id | empty |  | The benchmark this one replaces |
| `homepage` | URL | required |  | The benchmark's own page |
| `explainer` | [Explainer](#explainer) | empty |  | Plain-words explainer (P7.1); required for active benchmarks |
| `suite` | text | empty |  | Suite it was split from (D3b) |
| `tags` | list of text | empty |  | Secondary aspects, for filtering (D3b) |
| `lineage` | text | required |  | Shared by the versions of one benchmark; only the current one counts (D3c) |
| `primary_metric` | `resolve_rate` / `pass@1` / `pass@k` / `mean@k` / `worst@k` / `pass^k` / `medal_rate` / `test_pass_rate` / `criteria_pass_rate` / `mean_task_score` | required |  | The metric that counts towards family scores (D3c) |
| `aliases` | list of text | empty |  | Spellings sources use, including the version (P3.2) |
| `contamination_resistant` | bool | required |  | Built to limit leakage into training data; a filter, never a family (D3e) |
| `horizon` | `single-step` / `multi-step` / `long-horizon` | required |  | Length of a task (D3e) |
| `interaction` | `autonomous` / `simulated-user` | required |  | Whether a simulated user takes part (D3e) |
| `quality_metrics` | map of `resolve_rate` / `pass@1` / `pass@k` / `mean@k` / `worst@k` / `pass^k` / `medal_rate` / `test_pass_rate` / `criteria_pass_rate` / `mean_task_score` to `reliability` / `code_quality` / `integrity` / `efficiency` | empty |  | Which reported metrics measure which quality (D3f) |

Rules:

- Ids are unique within the file.

## Explainer

In: inside Benchmark.

Plain-words explainer for one benchmark (P7.1), checked against its sources.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `summary` | text | required | length ≥ 1 | What the agent must do and how it is graded |
| `example` | text | required | length ≥ 1 | One task, in plain words |
| `score_means` | text | required | length ≥ 1 | What a score of X% means |
| `caveats` | list of text | required | length ≥ 1, length ≤ 3 | What to keep in mind when reading a score |
| `sources` | list of URL | required | length ≥ 1 | Pages that every statement is on |
| `checked` | date | required |  | Date the statements were checked against the sources |

## Model

In: data/models.yaml.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `name` | text | required |  | Display name |
| `provider` | text | required |  | Who publishes the model |
| `open_weights` | bool | required |  | Whether the weights can be downloaded |
| `release_date` | date | empty |  | Release date |
| `aliases` | list of text | empty |  | Other spellings sources use |
| `params_total` | float | empty | > 0 | Total parameters, in billions |
| `params_active` | float | empty | > 0 | Active parameters per token, in billions |
| `licence` | text | empty |  | Licence name |
| `licence_type` | `permissive` / `restricted` / `proprietary` | empty |  | Kind of licence (D13) |
| `download_size_gb` | map of text to float | empty |  | Download size in GB, by quantisation |
| `local_runtime` | [LocalRuntime](#localruntime) | empty |  | Where to get it for a local run |
| `context_length` | int | empty | > 0 | Context window, in tokens |
| `memory_gb` | map of `4-bit` / `8-bit` / `16-bit` to float | empty |  | Memory a source states, by quantisation (D20) |
| `architecture` | [Architecture](#architecture) | empty |  | Config numbers for the memory estimate (D20) |
| `base_model` | id | empty |  | Model this variant was made from (D16); set together with variant |
| `variant` | `distilled` / `quantised` / `fine-tuned` | empty |  | How it was made from its base (D16) |
| `quantisation` | text | empty |  | Quantisation of the variant; only on a variant |

Rules:

- base_model and variant are set together; quantisation only on a variant (D16).
- Ids are unique within the file.

## LocalRuntime

In: inside Model.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `ollama` | text | empty |  | Ollama tag |
| `huggingface` | text | empty |  | Hugging Face repository |

## Architecture

In: inside Model.

Numbers from the model's config, for the KV-cache part of the memory estimate (D20).

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `layers` | int | empty | > 0 | Number of layers |
| `kv_heads` | int | empty | > 0 | Number of key-value heads |
| `head_dim` | int | empty | > 0 | Dimension of one head |
| `kv_lora_rank` | int | empty | > 0 | Compressed key-value rank, for latent attention (MLA) |
| `rope_dim` | int | empty | > 0 | Rotary position dimension |

## Scaffold

In: data/scaffolds.yaml.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `name` | text | required |  | Display name |
| `vendor` | text | empty |  | Who publishes the harness |
| `open_source` | bool | required |  | Whether its code is open source |
| `aliases` | list of text | empty |  | Other spellings sources use |
| `docs_url` | URL | empty |  | Official docs or repository (D15) |

Rules:

- Ids are unique within the file.

## AccessOption

In: data/access.yaml.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `model_id` | id | required |  | Model this gives access to |
| `scaffold_id` | id | empty |  | Harness, if the option is tied to one |
| `type` | `local` / `api` / `subscription` | required |  | Run locally, call an API or subscribe (D14) |
| `provider` | text | required |  | Who offers it |
| `price` | [Price](#price) | empty |  | Price as the provider states it |
| `usage_limits` | text | empty |  | Limits, as text |
| `data_region` | text | empty |  | Data region, as stated by the provider |
| `data_policy_url` | URL | empty |  | Provider's data policy |
| `docs_url` | URL | required |  | Official docs |
| `setup_url` | URL | empty |  | How to set it up |
| `as_of` | date | required |  | Date the facts were read |
| `source_url` | URL | required |  | Page the facts were read on |

Rules:

- Ids are unique within the file.

## Price

In: inside AccessOption.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `per_mtok_in` | float | empty | ≥ 0 | Price per million input tokens |
| `per_mtok_out` | float | empty | ≥ 0 | Price per million output tokens |
| `per_month` | float | empty | ≥ 0 | Price per month |

## Result

In: data/results.jsonl (one JSON object per line).

One score for one system (model + effort + scaffold, D1) on one benchmark.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `benchmark_id` | id | required |  | Benchmark |
| `benchmark_version` | text | required |  | Version the source ran |
| `split` | text | empty |  | Subset of the benchmark, if not the whole |
| `model_id` | id | required |  | Model |
| `effort` | text | empty |  | Effort or thinking setting |
| `scaffold_id` | id | required |  | Harness |
| `metric` | `resolve_rate` / `pass@1` / `pass@k` / `mean@k` / `worst@k` / `pass^k` / `medal_rate` / `test_pass_rate` / `criteria_pass_rate` / `mean_task_score` | required |  | What the score measures |
| `k` | int | empty | ≥ 1 | The k of a k metric; required for those, not allowed otherwise |
| `score` | float | required | ≥ 0, ≤ 100 | Score, in percent |
| `ci_low` | float | empty | ≥ 0, ≤ 100 | Lower confidence bound, in percent |
| `ci_high` | float | empty | ≥ 0, ≤ 100 | Upper confidence bound, in percent |
| `n_trials` | int | empty | ≥ 1 | Number of trials |
| `cost_per_task` | float | empty | ≥ 0 | Cost per task, in USD |
| `time_per_task` | float | empty | ≥ 0 | Time per task, in seconds |
| `tokens_in_per_task` | float | empty | ≥ 0 | Input tokens per task, to estimate API cost (D14) |
| `tokens_out_per_task` | float | empty | ≥ 0 | Output tokens per task, to estimate API cost (D14) |
| `reported_by` | `self` / `independent` / `maintainer` | required |  | Who reported the number (D2) |
| `source_url` | URL | required |  | Where the number was published |
| `source_type` | `leaderboard` / `aggregator` / `model-card` / `paper` / `blog` | required |  | Kind of page |
| `date_reported` | date | required |  | Date the source reports it (D4) |
| `date_fetched` | date | required |  | Date we read it; not before date_reported |
| `source_quote` | text | empty |  | Exact sentence or cell, for extracted rows (P3.2) |
| `locator` | text | empty | length ≥ 1 | Where in the source the number was read (P7c.2); required for every row in data/ |

Rules:

- k only and always for k metrics; the score lies inside its confidence bounds; date_fetched is not before date_reported.
- Every row names a known benchmark, model and harness, has a locator, and no two rows share a key.

## Source

In: sources.yaml.

A place results come from (P2.1); fetchers are driven by this registry.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `name` | text | required |  | Display name |
| `url` | URL | required |  | What the fetcher reads |
| `homepage` | URL | empty |  | Human-facing page, if different |
| `kind` | `leaderboard` / `aggregator` / `model-card` / `paper` / `feed` / `pricing` | required |  | Kind of source |
| `method` | `hf-dataset` / `json-api` / `github` / `html` / `llm-extract` / `rss` / `download` | required |  | How it is fetched or read |
| `benchmarks` | list of id | required |  | Benchmarks it reports |
| `trust` | `primary` / `aggregator` / `self-reported` | required |  | Who publishes the numbers (D2) |
| `enabled` | bool | `true` |  | Whether runs use it |
| `numbers` | bool | `true` |  | False if its terms do not allow reusing its numbers: linked only (P7c.1) |
| `notes` | text | empty |  | Anything a maintainer must know |
| `volatile` | list of text | empty |  | Regexes blanked out before hashing only (P2.5); the snapshot keeps the content as downloaded |
| `hash_on` | `raw` / `text` | `raw` |  | text hashes only the visible text of an HTML page, for pages whose scripts change on every request (P2.7) |
| `match` | text | empty |  | Feeds only: keep items whose title, summary or categories match, case-insensitive; categories appear as "category:<name>" (P2.6) |

Rules:

- volatile and match must be valid regular expressions.

## Watchlist

In: data/watchlist.yaml.

D11: the systems the page opens on, plus named presets.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `models` | list of text | required |  | Models of interest (D11) |
| `scaffolds` | list of text | empty |  | Harnesses of interest; empty means every harness variant |
| `presets` | map of text to [Preset](#preset) | required |  | Named selections |
| `default_preset` | text | required |  | Preset the page opens on |

Rules:

- Watchlist and presets use canonical ids; presets stay inside the watchlist; the default preset exists.

## Preset

In: inside Watchlist.

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `description` | text | empty |  | What the preset is for |
| `models` | list of text | required |  | Model ids, all in the watchlist |
| `scaffolds` | list of text | empty |  | Harness ids |

## GlossaryEntry

In: data/glossary.yaml.

A term the pages link to (P7.3).

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `id` | id | required |  | Canonical id: lowercase letters, digits, dots and hyphens |
| `term` | text | required |  | The term |
| `aliases` | list of text | empty |  | Other spellings |
| `definition` | text | required | length ≥ 1 | Plain-words definition |
| `see_also` | list of id | empty |  | Related terms |
| `sources` | list of URL | empty |  | Pages that support the definition |

Rules:

- see_also refers to known terms; no spelling is used by two terms; a missing file is an empty glossary.

## ChangelogEntry

In: data/changelog.yaml.

One dated line of the public changelog (P6.4). Neutral facts only (D12).

| Field | Type | Default | Limits | Meaning |
| --- | --- | --- | --- | --- |
| `date` | date | required |  | Date of the change |
| `kind` | `results` / `scores` / `prices` / `metadata` / `added` / `start` | required |  | Kind of change |
| `text` | text | required |  | One neutral sentence (D12) |
| `models` | list of id | empty |  | Models concerned |
| `benchmarks` | list of id | empty |  | Benchmarks concerned |

Rules:

- Newest first; models and benchmarks are known ids; a missing file is an empty changelog.

## Across files

Ids that point elsewhere exist; axis_order is unique; active benchmarks have an explainer; no model is its own base, directly or in a cycle.
