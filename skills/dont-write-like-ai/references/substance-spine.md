# Substance Spine

Use this when writing or judging long-form technical articles. Removing AI tells is not enough. A polished article can still feel AI-written when it has no real explanatory spine.

## Build The Spine Before Drafting

Answer these before writing:

1. What mechanism is the article teaching?
2. What misconception or lazy default is the article correcting?
3. What terms must be defined for the rest of the article to work?
4. What concrete example will carry the explanation?
5. What tradeoff makes the topic non-obvious?
6. What failure mode would an experienced engineer recognize?
7. What should the reader do differently after reading?

If these answers are weak, the draft will likely drift into generic advice even if the prose sounds human.

## Technical Article Depth Checklist

A strong technical article usually includes:

- A first-principles model: the small mental model that explains the whole topic.
- Definitions used only when they unlock later reasoning.
- One running example that changes as the article gets deeper.
- At least one number, constraint, query, architecture boundary, latency budget, capacity limit, or operational condition.
- A tradeoff that cannot be solved by a slogan.
- A failure mode and how it appears in production.
- A reason the obvious solution is incomplete.
- A decision rule or diagnostic question the reader can reuse.

## Warning Signs Of Polished Genericness

- The article starts with a broad problem and moves straight to best practices.
- Each section gives correct advice but does not build on the previous section.
- Examples are plausible but interchangeable.
- The article names tools before explaining the mechanism.
- The conclusion summarizes virtue instead of changing the reader's model.
- The draft could be republished under several product categories by replacing the nouns.

## Mechanism-First Rewrite Move

When a draft has good advice but weak depth:

1. Find the mechanism that makes the advice true.
2. Move that mechanism into the opening third of the article.
3. Define the measurement or signal that shows whether the mechanism is working.
4. Reorder later advice around that mechanism.
5. Cut advice that does not connect back to it.

Example: A caching article should not begin and end with Redis, TTLs, and invalidation. It should first teach why caches work: a smaller/faster store only helps when repeated reads hit it often enough, and the access pattern has locality. TTLs, keys, eviction, and invalidation make sense after that model exists.

## Topic Checklists

Use these as coverage prompts, not rigid outlines.

Do not force every topic item into every draft. First ask what the article promises. Then use the checklist to catch important missing concepts, weak ordering, or places where a draft gives best practices without explaining why they work.

### Caching

For a serious caching article, inspect whether the draft covers:

- Cache hierarchy: a small/fast layer near the caller in front of a larger/slower source.
- Hit, miss, and hit rate: the basic measurement that decides whether the cache is helping.
- Locality: temporal reuse, spatial or neighboring-data reuse, and geographic proximity when relevant.
- Eviction or replacement: what leaves the cache when memory is finite, including LRU/FIFO/time-aware policies where appropriate.
- Workload shape: read/write ratio, hot keys, high-cardinality keys, and skew.
- Correctness: staleness, invalidation, versioning, authorization boundaries, and negative caching.
- Failure behavior: cache outage, cold start, stampede, and fallback load on the database.
- Database-native caches: buffer pools, query/result caches, prepared statement or plan caches, and why app-level caches are not the only cache in the stack.
- Decision rule: when to cache, when to fix the query/index/schema, and when to avoid caching.

Missing any one item is not automatically bad. Missing the mechanism items, especially hit rate/locality/eviction, is a sign the article may be useful but shallow.
