#!/usr/bin/env python3
"""Deterministic signal scanner for AI-writing tells.

This is not an AI detector. It finds evidence for an editor or LLM to judge.
"""

from __future__ import annotations

import argparse
import bisect
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}


@dataclass
class Rule:
    category: str
    severity: str
    pattern: str
    note: str
    flags: int = re.IGNORECASE


@dataclass
class Signal:
    category: str
    severity: str
    line: int
    paragraph: int
    match: str
    note: str
    excerpt: str


def phrase_pattern(phrase: str) -> str:
    escaped = re.escape(phrase)
    escaped = escaped.replace(r"\ ", r"\s+")
    return r"\b" + escaped + r"\b"


def any_phrase(category: str, severity: str, phrases: Iterable[str], note: str) -> list[Rule]:
    return [Rule(category, severity, phrase_pattern(p), note) for p in phrases]


RULES: list[Rule] = []


TOPIC_CHECKLISTS: dict[str, list[tuple[str, str, str]]] = {
    "caching": [
        (
            "cache_hierarchy",
            r"\b(hierarchy|layer|near(?:er)? to|closer to|fast(?:er)?(?: memory| store| layer)?|slow(?:er)? source|primary (?:database|store)|buffer pool|cpu cache|cdn|edge cache|in-process cache|distributed cache)\b",
            "Explain cache hierarchy: a smaller/faster layer in front of a larger/slower source.",
        ),
        (
            "hit_miss_rate",
            r"\b(hit rate|cache hit|cache miss|miss rate|hit ratio|on a miss|on a hit)\b",
            "Define hits, misses, and hit rate as the basic measure of cache usefulness.",
        ),
        (
            "locality",
            r"\b(locality|temporal locality|spatial locality|geographic locality|nearby data|repeated reads|recently accessed|hot (?:key|keys|row|rows|data)|access pattern|skew)\b",
            "Teach locality or access-pattern shape; this explains why a cache works.",
        ),
        (
            "eviction_policy",
            r"\b(evict|eviction|replacement policy|LRU|least recently used|FIFO|least frequently used|LFU|time-aware|memory pressure|out of memory|capacity)\b",
            "Cover eviction/replacement because cache memory is finite.",
        ),
        (
            "correctness_staleness",
            r"\b(stale|staleness|TTL|time-to-live|invalidate|invalidation|version(?:ed|ing)?|negative cach(?:e|ing)|authorization|permission|tenant)\b",
            "Discuss correctness: stale data, invalidation, versioning, or boundaries.",
        ),
        (
            "failure_behavior",
            r"\b(stampede|thundering herd|cold start|cache outage|fallback|single-flight|request coalescing|jitter|degrade|circuit breaker)\b",
            "Discuss what happens when the cache is cold, down, or expires hot keys at once.",
        ),
        (
            "database_native_caches",
            r"\b(buffer pool|query cache|result cache|plan cache|prepared statement|page cache|database cache|storage engine|InnoDB|Postgres shared buffers|MySQL query cache)\b",
            "Mention database-native caches when writing about database-backed applications.",
        ),
        (
            "avoid_cache_decision",
            r"\b(missing index|fix the query|query plan|read replica|materialized view|summary table|denormali[sz]ed|pagination|do not cache|don't cache|avoid caching|no cache)\b",
            "Give a decision rule for when caching is the wrong fix.",
        ),
    ]
}

RULES += [
    Rule(
        "ai_process_artifact",
        "high",
        r"\b(as an AI language model|as a large language model|I (?:cannot|can't) (?:provide|offer|browse)|I'm sorry,? but)\b",
        "Visible assistant refusal or AI-process language.",
    ),
    Rule(
        "ai_process_artifact",
        "high",
        r"\b(turn\d+search\d+|oaicite|oai_citation|contentReference|attached_file|grok_card|attributableIndex|:::writing)\b",
        "Citation/search artifact that likely leaked from an AI tool.",
    ),
    Rule(
        "placeholder_text",
        "high",
        r"(\[(?:insert|add|topic|audience|company|citation|source)[^\]]*\]|\{(?:topic|audience|company|insert|citation|source)[^}]*\}|<insert[^>]*>)",
        "Unfilled template or prompt placeholder.",
    ),
    Rule(
        "knowledge_cutoff_disclaimer",
        "high",
        r"\b(as of my last (?:update|training update)|up to my last (?:update|training update)|based on available information|specific details (?:are|remain) (?:limited|scarce)|not widely (?:available|documented|disclosed)|in the provided sources|in the search results)\b",
        "Knowledge-cutoff or source-gap disclaimer.",
    ),
]

RULES += [
    Rule(
        "generic_intro",
        "high",
        r"^\s*(In today(?:'s|s)|In a world where|In an increasingly|As (?:the )?[\w -]{1,50}(?:landscape|industry|world|market|environment|technology|businesses|organizations|companies)[\w -]{0,50}(?:evolve|evolves|continues|adapt|navigate|undergo)|With the rise of|Now more than ever|As data plays|With data playing)",
        "Vague-change opening before a specific claim.",
        flags=re.IGNORECASE | re.MULTILINE,
    ),
    Rule(
        "generic_intro",
        "medium",
        r"\b(as the .* continues to evolve|today'?s fast-paced|rapidly changing|competitive business environment|digital transformation|future of work|changing demands|innovation at the forefront)\b",
        "Generic trend framing.",
    ),
]

RULES += any_phrase(
    "canned_notability",
    "medium",
    [
        "independent coverage",
        "regional media outlets",
        "national media outlets",
        "trade publications",
        "profiled in",
        "featured in",
        "cited in",
        "active social media presence",
        "strong digital presence",
        "significant coverage",
        "substantial coverage",
        "secondary coverage",
    ],
    "Canned notability, authority, or media-coverage framing.",
)

RULES += any_phrase(
    "inflated_significance",
    "medium",
    [
        "serves as",
        "stands as",
        "is a testament",
        "stands as a testament",
        "plays a vital role",
        "plays a significant role",
        "plays a crucial role",
        "pivotal moment",
        "key turning point",
        "lasting impact",
        "enduring legacy",
        "broader movement",
        "evolving landscape",
        "indelible mark",
        "deeply rooted",
        "rich tapestry",
        "underscores the importance",
        "highlights the importance",
        "solidifies its role",
        "setting the stage",
    ],
    "Importance claim that may be generic or unearned.",
)

RULES += any_phrase(
    "business_hype",
    "medium",
    [
        "unlock the power",
        "game-changer",
        "future-proof",
        "supercharge",
        "stay ahead of the curve",
        "revolutionizing the way",
        "transforming",
        "cutting-edge",
        "best-in-class",
        "next-generation",
        "seamless",
        "powerful",
        "intuitive",
        "comprehensive",
        "tailored",
        "scalable",
        "agile",
        "dynamic",
        "robust",
        "strategic advantage",
        "real value",
        "the real unlock",
        "that is where",
    ],
    "Business hype or prestige wording; verify it says something concrete.",
)

RULES += any_phrase(
    "promotional_tone",
    "medium",
    [
        "boasts",
        "vibrant",
        "rich history",
        "rich cultural heritage",
        "profound",
        "showcasing",
        "commitment to",
        "nestled",
        "in the heart of",
        "groundbreaking",
        "renowned",
        "diverse array",
        "must-see",
        "must-visit",
        "breathtaking",
        "stunning natural beauty",
    ],
    "Promotional or tourism-like tone.",
)

RULES += [
    Rule(
        "superficial_analysis",
        "medium",
        r",\s+(highlighting|underscoring|emphasizing|reflecting|symbolizing|showcasing|ensuring|contributing to|fostering|enhancing|positioning|cultivating|allowing|enabling)\b[^.?!;]{0,180}",
        "Gerund analysis clause may add interpretation without evidence.",
    ),
    Rule(
        "vague_attribution",
        "medium",
        r"\b(industry reports|observers (?:have )?(?:noted|cited|argue|say)|experts (?:argue|say|believe)|some critics (?:argue|say)|many believe|several sources|several publications|widely regarded as|it is widely believed)\b",
        "Vague authority or weasel attribution.",
    ),
    Rule(
        "editorializing",
        "medium",
        r"\b(it'?s important to (?:note|remember|consider)|it is important to (?:note|remember|consider)|it'?s worth noting|it is worth noting|it is crucial to|no discussion would be complete without|in this article,? we will|this article explores)\b",
        "Editorializing, didactic setup, or article self-reference.",
    ),
    Rule(
        "outline_like_conclusion",
        "medium",
        r"\b(despite (?:these|its) challenges|future outlook|challenges and legacy|looking ahead|as it continues to evolve|will continue to play (?:a|an) (?:key|important|vital|crucial) role)\b",
        "Generic challenges/future/legacy padding.",
    ),
    Rule(
        "section_summary",
        "medium",
        r"\b(in conclusion|in summary|to summarize|overall,|ultimately,)\b",
        "Formulaic summary or conclusion marker; judge by genre.",
    ),
]

RULES += [
    Rule(
        "negative_parallelism",
        "medium",
        r"\b(?:not (?:just|only) [^.?!;]{1,140} but(?: also)?|isn'?t just [^.?!;]{1,140}(?:,|;|--|—)?\s*(?:it'?s|it is)?|aren'?t just [^.?!;]{1,140}|more than just [^.?!;]{1,120}|rather than [^.?!;]{1,120})\b",
        "Contrastive reframe that AI often overuses.",
    ),
    Rule(
        "formulaic_transition",
        "low",
        r"\b(additionally|moreover|furthermore|in addition|on the other hand|in contrast|consequently|notably|ultimately|overall)\b",
        "Transition word; meaningful mainly in clusters.",
    ),
    Rule(
        "faux_conversation",
        "medium",
        r"\b(let'?s dive in|let'?s break it down|here'?s the thing|here'?s what you need to know|the bottom line|let'?s face it|but let'?s get real|what does this mean for you|it'?s no secret that|not all [\w -]+ are created equal|whether you'?re (?:a |an )?[\w -]+ or (?:a |an )?[\w -]+|why it matters)\b",
        "Formulaic conversational phrase.",
    ),
    Rule(
        "assistant_chatter",
        "medium",
        r"\b(of course!?|certainly!?|you'?re absolutely right|I hope this helps|would you like|let me know if|here is a detailed breakdown|more detailed breakdown)\b",
        "Assistant-like chat phrasing in user-facing prose.",
    ),
    Rule(
        "canned_assurance",
        "medium",
        r"\b(I assure you|my intention is|my goal is|I am committed to|we are committed to|aligns? with (?:the )?(?:aim|goal|goals|standards)|adhere(?:s)? to (?:the )?(?:policy|policies|guidelines|standards))\b",
        "Canned assurance of quality, good faith, or guideline adherence.",
    ),
    Rule(
        "feedback_invitation",
        "low",
        r"\b(if you have any (?:concerns|suggestions|feedback)|if there are specific (?:sections|areas)|I (?:am|would be) (?:happy|willing) to address|I (?:am open to|welcome|would appreciate) (?:any )?(?:additional|further)?\s*(?:input|guidance|feedback))\b",
        "Canned invitation for feedback; meaningful mainly in clusters.",
    ),
    Rule(
        "focus_on_content_deflection",
        "medium",
        r"\b(?:(?:rather than|instead of) (?:making )?(?:accusations|accusatory|speculation|speculative)|let'?s focus on (?:the )?(?:content|article|substance)|unsupported speculation|unsubstantiated accusation|stylistic indications)\b",
        "Formulaic dispute language that may dodge substance.",
    ),
    Rule(
        "source_assessment_request",
        "medium",
        r"\b(?:experienced|uninvolved|neutral) editor\b[^.?!]{0,180}\b(?:reliable|independent|significant|secondary) (?:coverage|sources?)\b|\bwhich (?:of these|of the current) (?:sources|references).{0,120}\b(?:reliable|independent|significant)\b",
        "Canned request for source assessment.",
    ),
]

RULES += any_phrase(
    "ai_vocabulary",
    "low",
    [
        "unlock",
        "leverage",
        "optimize",
        "streamline",
        "harness",
        "unleash",
        "enhance",
        "elevate",
        "foster",
        "delve",
        "underscore",
        "meticulous",
        "intricate",
        "pivotal",
        "crucial",
        "essential",
        "key",
        "nuanced",
        "innovative",
        "intersection",
        "landscape",
        "tapestry",
        "testament",
        "valuable",
        "modern",
        "today's",
        "unprecedented",
        "proactive",
        "aligned",
    ],
    "Common AI-favored vocabulary; judge density, not individual words.",
)

RULES += [
    Rule(
        "plain_verb_avoidance",
        "low",
        r"\b(utili[sz]e[sd]?|facilitat(?:e|es|ed|ing)|serves as|stands as|represents a|marks a|boasts|features|maintains|offers)\b",
        "Possible avoidance of simpler verbs such as is, has, uses, or made.",
    ),
    Rule(
        "rule_of_three",
        "low",
        r"\b([a-z][a-z-]+),\s+([a-z][a-z-]+),\s+(?:and|or)\s+([a-z][a-z-]+)\b",
        "Neat three-item sequence; check whether the list is real or decorative.",
    ),
    Rule(
        "rhetorical_fragment",
        "low",
        r"(?m)^\s*(The goal|The result|The challenge|The solution|The takeaway|Why it matters)\?\s*$",
        "Formulaic standalone rhetorical label.",
    ),
    Rule(
        "markdown_or_format_artifact",
        "medium",
        r"(?m)^\s*[-*]\s+\*\*[^*\n]{1,60}\*\*\s*[:\-]",
        "Bold-lead bullet list; useful only if labels genuinely help scanning.",
    ),
    Rule(
        "markdown_or_format_artifact",
        "medium",
        r"```|^\s{0,3}#{1,6}\s+|^\s*---\s*$",
        "Markdown artifact; only an issue when the target surface is not Markdown.",
        flags=re.IGNORECASE | re.MULTILINE,
    ),
    Rule(
        "citation_artifact",
        "high",
        r"\b(doi:\s*10\.\d{4,9}/xxx|ISBN\s*(?:TODO|TBD)|utm_source=|ref=chatgpt|ref=blakestockton\.com|google\.[a-z.]+/search\?|bing\.com/search\?)\b",
        "Citation, tracking, or source artifact to verify.",
    ),
    Rule(
        "formal_surface_mismatch",
        "low",
        r"(?m)^\s*(Subject|Dear [A-Z][A-Za-z .-]+|Sincerely|Best regards|Kind regards|Regards),?\s*$",
        "Letter/email formatting can be a surface mismatch outside email.",
    ),
]


def split_paragraphs(text: str) -> list[tuple[int, str]]:
    parts: list[tuple[int, str]] = []
    for match in re.finditer(r"\S(?:.*?(?:\n\s*\n|$))", text, flags=re.DOTALL):
        paragraph = match.group(0).strip()
        if paragraph:
            parts.append((match.start(), paragraph))
    return parts


def split_sentences(paragraph: str) -> list[str]:
    rough = re.split(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])", paragraph.strip())
    return [s.strip() for s in rough if s.strip()]


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", text))


def line_starts(text: str) -> list[int]:
    starts = [0]
    for match in re.finditer("\n", text):
        starts.append(match.end())
    return starts


def line_for(starts: list[int], pos: int) -> int:
    return bisect.bisect_right(starts, pos)


def paragraph_for(paragraphs: list[tuple[int, str]], pos: int) -> int:
    starts = [p[0] for p in paragraphs]
    return max(1, bisect.bisect_right(starts, pos))


def excerpt_for(text: str, pos: int, width: int = 100) -> str:
    start = max(0, pos - width // 2)
    end = min(len(text), pos + width // 2)
    snippet = " ".join(text[start:end].split())
    return snippet


def clean_match(value: str) -> str:
    value = " ".join(value.split())
    if len(value) > 120:
        return value[:117] + "..."
    return value


def add_signal(
    signals: list[Signal],
    text: str,
    starts: list[int],
    paragraphs: list[tuple[int, str]],
    pos: int,
    category: str,
    severity: str,
    match: str,
    note: str,
) -> None:
    signals.append(
        Signal(
            category=category,
            severity=severity,
            line=line_for(starts, pos),
            paragraph=paragraph_for(paragraphs, pos),
            match=clean_match(match),
            note=note,
            excerpt=excerpt_for(text, pos),
        )
    )


def scan_rules(text: str, starts: list[int], paragraphs: list[tuple[int, str]]) -> list[Signal]:
    signals: list[Signal] = []
    seen: set[tuple[str, int, str]] = set()
    for rule in RULES:
        for match in re.finditer(rule.pattern, text, flags=rule.flags):
            key = (rule.category, match.start(), match.group(0).lower())
            if key in seen:
                continue
            seen.add(key)
            add_signal(
                signals,
                text,
                starts,
                paragraphs,
                match.start(),
                rule.category,
                rule.severity,
                match.group(0),
                rule.note,
            )
    return signals


def scan_colons(text: str, starts: list[int], paragraphs: list[tuple[int, str]]) -> list[Signal]:
    signals: list[Signal] = []
    para_has_colon = []
    for idx, (start, para) in enumerate(paragraphs, start=1):
        colon_count = para.count(":")
        para_has_colon.append(colon_count > 0)
        if colon_count >= 3:
            add_signal(
                signals,
                text,
                starts,
                paragraphs,
                start,
                "colon_overload",
                "medium",
                f"{colon_count} colons in paragraph {idx}",
                "Multiple colons in one paragraph can feel generated or overly instructional.",
            )
    for i in range(len(para_has_colon) - 2):
        if all(para_has_colon[i : i + 3]):
            add_signal(
                signals,
                text,
                starts,
                paragraphs,
                paragraphs[i][0],
                "colon_overload",
                "medium",
                f"paragraphs {i + 1}-{i + 3} all contain colons",
                "Three colon-bearing paragraphs in a row is a useful colon-overload smell.",
            )
            break
    heading_colons = []
    for match in re.finditer(r"(?m)^\s{0,3}#{1,6}\s+.+:.+$", text):
        heading_colons.append(match.start())
    if len(heading_colons) >= 3:
        add_signal(
            signals,
            text,
            starts,
            paragraphs,
            heading_colons[0],
            "colon_overload",
            "low",
            f"{len(heading_colons)} markdown headings contain colons",
            "Repeated colon headings can create a generated-outline feel.",
        )
    return signals


def scan_em_dash(text: str, starts: list[int], paragraphs: list[tuple[int, str]]) -> list[Signal]:
    count = text.count("—")
    words = max(1, word_count(text))
    per_1000 = count * 1000 / words
    signals: list[Signal] = []
    if count >= 4 or per_1000 >= 3:
        pos = text.find("—")
        add_signal(
            signals,
            text,
            starts,
            paragraphs,
            pos,
            "em_dash_density",
            "low",
            f"{count} em dashes ({per_1000:.1f}/1k words)",
            "Em dash density is meaningful mainly with other style tells.",
        )
    return signals


def scan_title_case_headings(text: str, starts: list[int], paragraphs: list[tuple[int, str]]) -> list[Signal]:
    signals: list[Signal] = []
    title_case_positions = []
    for match in re.finditer(r"(?m)^(\s{0,3}#{1,6}\s+)(.+)$", text):
        heading = match.group(2).strip("# ").strip()
        words = re.findall(r"[A-Za-z][A-Za-z'-]*", heading)
        if len(words) < 4:
            continue
        cap = sum(1 for w in words if w[:1].isupper())
        if cap / len(words) >= 0.65:
            title_case_positions.append(match.start(2))
    if len(title_case_positions) >= 3:
        add_signal(
            signals,
            text,
            starts,
            paragraphs,
            title_case_positions[0],
            "title_case_headings",
            "low",
            f"{len(title_case_positions)} title-case markdown headings",
            "Title case everywhere can add to a generated-outline feel in casual prose.",
        )
    return signals


def scan_sentence_stacking(text: str, starts: list[int], paragraphs: list[tuple[int, str]]) -> list[Signal]:
    signals: list[Signal] = []
    bridge_re = re.compile(
        r"\b(because|but|so|however|although|though|since|while|whereas|which|that means|for example|for instance|instead|therefore|as a result)\b",
        re.IGNORECASE,
    )
    for idx, (start, para) in enumerate(paragraphs, start=1):
        sentences = split_sentences(para)
        if len(sentences) < 4:
            continue
        lengths = [word_count(s) for s in sentences]
        if not lengths:
            continue
        avg = sum(lengths) / len(lengths)
        stdev = statistics.pstdev(lengths) if len(lengths) > 1 else 0
        bridge_count = sum(1 for s in sentences if bridge_re.search(s))
        shortish = 6 <= avg <= 22
        flat = stdev <= 7
        low_bridge = bridge_count / len(sentences) <= 0.25
        same_start_count = Counter(
            (re.match(r"^[\"'(\[]?([A-Za-z]+)", s) or re.match(r"$^", "")).group(1).lower()
            for s in sentences
            if re.match(r"^[\"'(\[]?[A-Za-z]+", s)
        )
        repeated_start = same_start_count and same_start_count.most_common(1)[0][1] >= 3
        if (shortish and flat and low_bridge) or repeated_start:
            add_signal(
                signals,
                text,
                starts,
                paragraphs,
                start,
                "sentence_stacking",
                "medium",
                f"paragraph {idx}: {len(sentences)} sentences, avg {avg:.1f} words, stdev {stdev:.1f}",
                "Paragraph may read like isolated facts without flow or point of view.",
            )
    return signals


def scan_ai_vocab_density(signals: list[Signal], text: str) -> list[Signal]:
    words = max(1, word_count(text))
    vocab_hits = [s for s in signals if s.category == "ai_vocabulary"]
    density = len(vocab_hits) * 1000 / words
    if len(vocab_hits) >= 8 and density >= 8:
        first = vocab_hits[0]
        return [
            Signal(
                category="ai_vocabulary_density",
                severity="medium",
                line=first.line,
                paragraph=first.paragraph,
                match=f"{len(vocab_hits)} AI-vocabulary hits ({density:.1f}/1k words)",
                note="Density of AI-favored words matters more than any single word.",
                excerpt=first.excerpt,
            )
        ]
    return []


def scan_topic_coverage(
    text: str,
    starts: list[int],
    paragraphs: list[tuple[int, str]],
    topic: str,
) -> list[Signal]:
    if topic == "none":
        return []
    checklist = TOPIC_CHECKLISTS.get(topic)
    if not checklist:
        return [
            Signal(
                category="topic_coverage",
                severity="low",
                line=1,
                paragraph=1,
                match=topic,
                note=f"No built-in topic checklist for {topic!r}; use manual substance-spine review.",
                excerpt="",
            )
        ]
    signals: list[Signal] = []
    for name, pattern, note in checklist:
        if not re.search(pattern, text, flags=re.IGNORECASE):
            signals.append(
                Signal(
                    category=f"missing_topic_coverage:{name}",
                    severity="medium",
                    line=1,
                    paragraph=1,
                    match=name,
                    note=note,
                    excerpt="",
                )
            )
    missing_mechanism = [
        s
        for s in signals
        if s.category
        in {
            "missing_topic_coverage:hit_miss_rate",
            "missing_topic_coverage:locality",
            "missing_topic_coverage:eviction_policy",
            "missing_topic_coverage:cache_hierarchy",
        }
    ]
    if len(missing_mechanism) >= 2:
        signals.insert(
            0,
            Signal(
                category="missing_mechanism_spine",
                severity="high",
                line=1,
                paragraph=1,
                match=f"{len(missing_mechanism)} core caching mechanism items missing",
                note="The draft may give useful advice without teaching the mechanism that makes caching work.",
                excerpt="",
            ),
        )
    return signals


def adjust_for_context(signal: Signal, context: str) -> Signal:
    if context in {"email", "slack"} and signal.category == "assistant_chatter":
        signal.severity = "low"
    if context == "wikipedia" and signal.category in {
        "canned_notability",
        "markdown_or_format_artifact",
        "citation_artifact",
        "promotional_tone",
        "vague_attribution",
    }:
        signal.severity = "high"
    if context in {"business", "landing_page"} and signal.category in {"business_hype", "generic_intro"}:
        signal.severity = "high"
    return signal


def metrics(text: str, signals: list[Signal]) -> dict[str, object]:
    words = word_count(text)
    paragraphs = split_paragraphs(text)
    sentences = [s for _, p in paragraphs for s in split_sentences(p)]
    severity_counts = Counter(s.severity for s in signals)
    category_counts = Counter(s.category for s in signals)
    return {
        "words": words,
        "paragraphs": len(paragraphs),
        "sentences": len(sentences),
        "signals": len(signals),
        "signals_per_1000_words": round(len(signals) * 1000 / max(1, words), 2),
        "severity_counts": dict(severity_counts),
        "top_categories": dict(category_counts.most_common(12)),
    }


def scan(text: str, context: str, topic: str) -> tuple[dict[str, object], list[Signal]]:
    starts = line_starts(text)
    paragraphs = split_paragraphs(text)
    signals = []
    signals.extend(scan_rules(text, starts, paragraphs))
    signals.extend(scan_colons(text, starts, paragraphs))
    signals.extend(scan_em_dash(text, starts, paragraphs))
    signals.extend(scan_title_case_headings(text, starts, paragraphs))
    signals.extend(scan_sentence_stacking(text, starts, paragraphs))
    signals.extend(scan_ai_vocab_density(signals, text))
    signals.extend(scan_topic_coverage(text, starts, paragraphs, topic))
    signals = [adjust_for_context(s, context) for s in signals]
    signals.sort(key=lambda s: (SEVERITY_RANK.get(s.severity, 9), s.line, s.category, s.match.lower()))
    return metrics(text, signals), signals


def markdown_report(summary: dict[str, object], signals: list[Signal], max_examples: int) -> str:
    lines = []
    lines.append("# AI-Writing Signal Audit")
    lines.append("")
    lines.append(
        f"Words: {summary['words']} | Paragraphs: {summary['paragraphs']} | "
        f"Sentences: {summary['sentences']} | Signals: {summary['signals']} | "
        f"Signals/1k words: {summary['signals_per_1000_words']}"
    )
    lines.append("")
    sev = summary.get("severity_counts", {})
    lines.append(
        "Severity: "
        + ", ".join(f"{name}={sev.get(name, 0)}" for name in ["high", "medium", "low"])
    )
    lines.append("")
    top = summary.get("top_categories", {})
    if top:
        lines.append("Top categories: " + ", ".join(f"{k}={v}" for k, v in top.items()))
        lines.append("")
    if not signals:
        lines.append("No deterministic signals found. Still review manually for specificity, voice, and substance.")
        return "\n".join(lines)

    lines.append("## Evidence")
    grouped: dict[str, list[Signal]] = defaultdict(list)
    for signal in signals:
        grouped[signal.severity].append(signal)
    remaining = max_examples
    for severity in ["high", "medium", "low"]:
        bucket = grouped.get(severity, [])
        if not bucket:
            continue
        lines.append("")
        lines.append(f"### {severity.title()}")
        for signal in bucket:
            if remaining <= 0:
                break
            lines.append(
                f"- `{signal.category}` line {signal.line}, paragraph {signal.paragraph}: "
                f"\"{signal.match}\" - {signal.note}"
            )
            lines.append(f"  Context: {signal.excerpt}")
            remaining -= 1
        if remaining <= 0:
            omitted = len(signals) - max_examples
            if omitted > 0:
                lines.append("")
                lines.append(f"({omitted} additional signals omitted; rerun with --max-examples to show more.)")
            break

    lines.append("")
    lines.append("## Manual Review Prompts")
    lines.append("- Which flagged phrases are necessary, and which are generic filler?")
    lines.append("- Which paragraph has the densest cluster of signals?")
    lines.append("- Where can a broad claim become a specific fact, example, number, or named source?")
    lines.append("- Where did polish soften the author's real judgment?")
    if any(s.category.startswith("missing_topic_coverage") or s.category == "missing_mechanism_spine" for s in signals):
        lines.append("- Which topic-coverage gaps are actually required by this draft's promise, and which are optional?")
    return "\n".join(lines)


def read_input(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan prose for deterministic AI-writing signals.")
    parser.add_argument("path", nargs="?", help="Text/Markdown file to scan. Reads stdin when omitted.")
    parser.add_argument(
        "--context",
        choices=["general", "article", "business", "landing_page", "wikipedia", "email", "slack"],
        default="general",
        help="Adjust severity for the target writing surface.",
    )
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--max-examples", type=int, default=40)
    parser.add_argument(
        "--topic",
        default="none",
        help="Optional topic checklist. Built in: caching. Use to catch polished-but-shallow drafts.",
    )
    args = parser.parse_args()

    text = read_input(args.path)
    summary, signals = scan(text, args.context, args.topic)
    if args.format == "json":
        print(json.dumps({"summary": summary, "signals": [asdict(s) for s in signals]}, indent=2))
    else:
        print(markdown_report(summary, signals, args.max_examples))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
