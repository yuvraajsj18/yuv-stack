# Revision Playbook

Use this when turning an audit into better writing.

## Repair Strategy

1. Preserve the author's intent and factual claims.
2. Remove throat-clearing before rewriting sentences.
3. Replace generic abstractions with specific facts, examples, data, names, constraints, or stakes.
4. Restore direct verbs.
5. Break formulaic structures.
6. Vary rhythm without adding decoration.
7. Keep the voice slightly imperfect if that is how the author naturally sounds.
8. For technical articles, repair missing mechanism before repairing style. A clean paragraph with no model is still weak.

## Pattern Fixes

### Generic Intro

Replace a broad trend opening with one of:

- A concrete moment: "The deploy failed after the schema migration, not during the code change."
- A number: "Six of the ten bakers never opened the recipe app again."
- A contradiction: "The feature looked adopted in aggregate, but almost nobody returned to it."
- A direct claim: "The onboarding problem is not education. It is timing."

### Inflated Significance

Cut the importance claim or make it earn its place.

Weak: "This launch marks a pivotal moment in the evolving observability landscape."

Stronger: "This launch matters because teams can now query traces and logs from the same workflow without exporting data."

### Superficial Analysis Clause

Delete empty gerund endings.

Weak: "The new process reduces manual review time, improving operational efficiency."

Stronger: "The new process removes two manual review steps and saves about 30 minutes per ticket."

### Vague Attribution

Name the source or remove the claim.

Weak: "Industry experts say bakers are shifting toward unified recipe platforms."

Stronger: "Four of the ten bakers we interviewed keep their recipes in three different apps."

### Negative Parallelism

State the positive claim.

Weak: "This is not just a dashboard, it is a decision-making hub."

Stronger: "The dashboard shows the three metrics managers use in the weekly planning meeting."

### Red-Flag Vocabulary

Translate prestige words into plain meaning:

- unlock -> allow, reveal, make possible
- leverage -> use
- streamline -> remove steps from
- robust -> reliable under named condition
- seamless -> no extra login, no manual export, no page reload, etc.
- strategic -> tied to revenue, risk, adoption, retention, or another named goal

### Colon Overload

Use one of:

- Split into two sentences.
- Turn the label into the subject.
- Use a comma if the second half is short.
- Remove the setup phrase before the colon.

### Sentence Stacking

Use the sentence-stacking fix formula:

1. Identify the main point of the paragraph.
2. Combine two related facts.
3. Add one causal bridge.
4. Remove one standalone sentence.
5. Add one detail that shows judgment or stakes.

### Tone Softening

Replace cushioning with accountable language.

Weak: "While the launch faced some challenges, there are opportunities to improve alignment."

Stronger: "We missed the launch date because design and engineering were using different acceptance criteria."

## Audit Response Template

```markdown
**Findings**
- [High] Generic intro: Starts from a broad trend instead of the actual point. Example: "..."
- [Medium] Superficial analysis: Adds importance without evidence. Example: "..."
- [Medium] Sentence stacking: Paragraph 3 reads like isolated facts.

**Rewrite Direction**
Start with the concrete problem, keep the author's direct claim, remove formulaic transitions, and add one source-backed detail.

**Suggested Rewrite**
...
```

## Rewrite Checklist

- Does the first paragraph say something only this draft could say?
- Does the article teach the mechanism that makes the advice true?
- Are the important terms defined before later sections depend on them?
- Did every importance claim earn its place?
- Did every source claim name the source or evidence?
- Are there fewer formula phrases than before?
- Are colons, dashes, bold labels, and bullets used intentionally?
- Does the piece preserve the author's judgment?
- Would the reader feel informed rather than managed?

## Prompting Guidance For Future Drafts

Use light constraints, not a huge banned-word wall:

```text
Write in a direct, specific voice. Avoid generic trend intros, formula transitions, inflated significance claims, and "not just X but Y" structures. Use concrete facts, real constraints, and varied sentence rhythm.
```

After drafting, use a critic pass:

```text
Audit this for AI-writing tells. Highlight generic openings, inflated importance claims, vague authority, superficial analysis clauses, red-flag words, colon overload, sentence stacking, and places where my actual judgment is missing. Do not rewrite yet.
```

Then revise locally:

```text
Rewrite only the flagged sections. Keep my meaning and directness. Replace generic claims with specifics from the draft. Do not add new facts.
```
