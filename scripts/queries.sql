-- Example queries for a map's exports/sources.sqlite
-- Run with:  sqlite3 maps/chips/exports/sources.sqlite < scripts/queries.sql
-- or open the file in DB Browser for SQLite / Datasette / VS Code SQLite extension.
.headers on
.mode column

-- 1. Which sources carry the most weight in the map?
SELECT id, publisher, kind, claims, verified
FROM sources ORDER BY claims DESC LIMIT 10;

-- 2. Which organisations are cited by the most sources? (potential single points of failure in the evidence)
SELECT o.name, COUNT(DISTINCT c.source_id) AS sources, SUM(c.n) AS mentions
FROM citations c JOIN orgs o ON o.id = c.org_id
WHERE c.kind = 'cites'
GROUP BY o.id ORDER BY sources DESC LIMIT 10;

-- 3. Every claim behind one node or relationship, with quote and page
SELECT e.source_id, e.claim, e.quote, e.page, e.confidence, e.status
FROM evidence e WHERE e.target = 'hbm';

-- 4. Relationships that rest on a single source
SELECT r.id, r.src, r.rel, r.dst, MIN(e.source_id) AS only_source
FROM relations r JOIN evidence e ON e.target = r.id
GROUP BY r.id HAVING COUNT(DISTINCT e.source_id) = 1;

-- 5. Claims not yet verified against a PDF
SELECT target, source_id, status, claim FROM evidence WHERE status <> 'verified';

-- 6. How much does the map rely on news vs. reports vs. analysis?
SELECT s.kind, COUNT(*) AS claims, ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM evidence), 1) AS pct
FROM evidence e JOIN sources s ON s.id = e.source_id GROUP BY s.kind ORDER BY claims DESC;

-- 7. Second-hand evidence: sources that cite SemiAnalysis, and which claims they back
SELECT DISTINCT e.source_id, e.target, e.claim
FROM evidence e JOIN citations c ON c.source_id = e.source_id
WHERE c.org_id = 'semianalysis' AND c.kind = 'cites';
