---
name: dont-write-like-ai
description: Audit and revise drafts so they do not sound AI-generated. Use when the user asks to detect, review, remove, reduce, or rewrite AI-writing tells, AI slop, ChatGPT-style prose, generic LLM phrasing, over-polished business writing, Wikipedia-style AI indicators, red-flag AI words/phrases, sentence stacking, colon overuse, vague-change intros, or "don't write like AI" issues in articles, emails, Slack messages, docs, landing pages, social posts, or other prose.
---

# Don't Write Like AI

## Core Principle

Treat this as a writing-quality audit, not an authorship detector. Do not claim text was written by AI from style alone. Identify reader-visible tells, explain why they weaken the draft, then revise with context, specificity, judgment, and voice.

## Main Instruction

**Write in verbal style rather than nominal style.** Put the action in a verb, not in a noun made from a verb.

- Nominal: "The implementation of caching led to a reduction in latency."
- Verbal: "We added a cache, and latency dropped."

Apply this to every rewrite, and flag nominal style in audits.

## Quick Workflow

1. Determine the writing context and stakes:
   - Heart: emotional or trust-heavy writing. AI should mostly stay out; preserve the writer's real voice.
   - Head: judgment, leadership, persuasion, or personal perspective. AI can help, but the author's thinking must be obvious.
   - Hands: operational writing where accuracy and clarity matter more than authorship.
2. For long-form or technical writing, build a substance spine before style cleanup. Read `references/substance-spine.md` when writing, rewriting, or judging an article-length draft.
3. Run the deterministic scanner when the text is more than a few paragraphs, available in a file, or likely to contain repeated pattern issues:

```bash
python3 <this skill folder>/scripts/ai_writing_audit.py draft.md --context article
```

Use stdin when the text is not in a file:

```bash
pbpaste | python3 <this skill folder>/scripts/ai_writing_audit.py --context business
```

Use a topic checklist when available:

```bash
python3 <this skill folder>/scripts/ai_writing_audit.py draft.md --context article --topic caching
```

Topic-checklist findings are substance gaps, not AI-style tells. Use them to improve depth and structure; do not report them as evidence that text sounds AI-written.

4. Read `references/pattern-taxonomy.md` for deep audits, especially when the user asks to cover all AI-writing patterns.
5. Read `references/revision-playbook.md` before rewriting or giving an edit plan.
6. Combine script evidence with LLM judgment. The script finds clues; you decide what matters in context.
7. Return findings first, then edits:
   - Give the highest-signal issues, grouped by pattern.
   - Quote only the minimum phrase needed to identify the problem.
   - Explain the reader effect.
   - Provide a replacement or rewrite when useful.

## Judgment Rules

- Look for clusters. One em dash, one transition word, or one polished phrase is not meaningful. Multiple tells in the same paragraph are meaningful.
- Prefer concrete editorial language: "This reads generic because..." or "This weakens trust because..." Avoid "This is AI-written."
- Preserve useful directness, domain terms, and deliberate style. Do not sand the draft into bland "human-sounding" prose.
- Ask whether the sentence says something specific, sourced, or earned. Generic importance claims, vague trends, and polished summaries are usually weaker than plain facts.
- In high-stakes relationship writing, prioritize sincerity over polish. In operational writing, prioritize accuracy, density, and clear structure.
- If the user asks for a rewrite, make the fewest changes needed to remove the tells while keeping meaning intact.
- For article-length technical writing, do not stop at removing bad phrases. Check whether the piece teaches a mechanism, defines the important terms, uses examples to prove claims, and explains tradeoffs from first principles.

## When To Load References

- Load `references/pattern-taxonomy.md` for full audits, pattern inventories, or unfamiliar genres.
- Load `references/revision-playbook.md` for rewriting, before/after edits, or prompt guidance.
- Load `references/substance-spine.md` for article writing, technical explainers, or cases where the draft sounds polished but generic.
- Load `references/source-map.md` only when provenance of the skill's guidance matters.

## Scanner Interpretation

The scanner reports deterministic signals such as phrase matches, generic intros, negative parallelism, superficial analysis clauses, colon overload, em dash density, AI-citation artifacts, placeholder text, sentence-stacking risk, and optional topic-coverage gaps.

Use its output this way:

- High severity: usually inspect and repair unless there is an obvious contextual reason to keep it.
- Medium severity: inspect in clusters; repair when it makes the writing generic, promotional, evasive, or too smooth.
- Low severity: use as a style smell, not a finding by itself.
- Repeated signals in one paragraph outrank isolated signals scattered across a long draft.
- Topic-coverage signals: evaluate whether missing concepts matter for this draft's promise. They are closer to an editorial brief check than a style critique.

## Output Shape

For an audit:

```markdown
**Findings**
- [High] Pattern name: why it matters. Example: "short phrase..."
- [Medium] Pattern name: why it matters. Example: "short phrase..."

**Fix Direction**
Rewrite toward specific facts, active verbs, real stakes, varied rhythm, and the author's point of view.
```

For a rewrite:

1. Briefly name the main patterns removed.
2. Provide the revised text.
3. Note any facts that need the user to supply evidence or specifics.
