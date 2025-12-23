# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains a web crawler for Ripple Insights blog articles and a custom Claude Code skill for generating comprehensive market research reports. The primary project is a blog crawler that extracts and analyzes Ripple's official blog content with payment-related relevance scoring.

## Common Commands

### Running the Blog Crawler

**Full crawl (all 68 pages, ~23-25 minutes):**
```bash
python3 ripple_crawler.py
```

**Quick mode (first 3 pages for testing, ~2 minutes):**
```bash
python3 ripple_crawler.py --quick
```

**Monitor crawl progress in real-time:**
```bash
./monitor_progress.sh
```

### Working with Generated Markdown Files

The crawler generates markdown files in the `ripple_blogs/` directory:
- **`00_README.md`**: Summary index of all crawled articles with statistics
- **`01-248.md`**: High relevance articles (🔴 contain 5+ payment keywords)
- **`249-504.md`**: Medium relevance articles (🟡 contain 2-4 payment keywords)
- **`505+.md`**: Low relevance articles (⚪ contain <2 payment keywords)

Articles are numbered by payment relevance score, not chronologically.

## Code Architecture

### Blog Crawler (`ripple_crawler.py`)

The crawler is structured as a single `RippleBlogCrawler` class with four main phases:

**1. Link Discovery (`get_all_blog_links()`)**
- Iterates through all 68 pages of `https://ripple.com/insights/`
- Extracts blog article URLs using BeautifulSoup
- Filters out navigation, category, author pages using path depth heuristics
- Result: ~606 unique blog URLs

**2. Content Extraction (`extract_blog_content()`)**
- Downloads each blog article HTML
- Extracts: title, date, author, description, and full content
- Calculates "payment_relevance" score by counting matches of 10 keywords:
  - Core payment terms: `payment`, `transfer`, `transaction`, `settlement`, `liquidity`, `corridor`
  - Product/blockchain terms: `stablecoin`, `RLUSD`, `XRP`
  - Ripple-specific: `cross-border`
- Returns structured data dictionary per article

**3. Batch Processing (`crawl_all_blogs()`)**
- Processes all links with error handling and progress reporting
- Rate-limiting: 1 second delay between requests
- Tracks failed URLs for diagnostics
- Returns list of successfully crawled blogs

**4. Markdown Generation (`save_blogs_as_markdown()`)**
- Sorts articles by payment_relevance (highest first)
- Creates individual markdown file per article with metadata
- Generates summary index `00_README.md` with:
  - Sortable table of all articles
  - Statistics breakdown by relevance tier
  - Keywords legend

### Relevance Scoring System

Articles are scored by counting payment-related keyword occurrences in: title + description + content. This simple keyword-matching approach is effective for identifying payment-related content from Ripple's business-focused blogs.

**Classification:**
- **🔴 High Relevance** (5+ keywords): 248 articles on core payment topics
- **🟡 Medium Relevance** (2-4 keywords): 256 articles with secondary payment focus
- **⚪ Low Relevance** (<2 keywords): 102 articles on other Ripple topics

### Key Implementation Details

**Error Handling:** Individual article failures don't halt the crawl. Failed URLs are logged and reported separately.

**Request Strategy:**
- User-Agent header to identify as a browser crawler
- 0.5 second delay during link discovery, 1 second during content extraction
- 10-second timeout per request
- UTF-8 encoding explicitly set

**HTML Parsing Heuristics:**
- Article content extracted from `<article>`, `<main>`, or class-based containers
- Falls back to all `<p>` tags if structured containers not found
- Metadata extracted from meta tags, <time> elements, and header text
- Multiple fallback methods for date extraction (datetime attribute, meta tags, text search)

**File Naming:**
- Format: `NNN_Title_first_50_chars.md` (NNN = zero-padded index)
- Illegal characters (/, \) replaced with hyphens
- Files directly in `ripple_blogs/` directory (no subdirectories)

## Data Quality & Limitations

**Strengths:**
- 100% crawl success rate (606/606 articles)
- Chronological span: 2016-2025 (9+ years)
- Metadata fields: title, date, author, description, content, URL, payment_relevance
- UTF-8 encoded, ready for text analysis

**Limitations:**
- **Ripple-centric perspective**: Only official Ripple Insights content
- **Incomplete metadata**: Some older articles lack publish dates or authors
- **Payment scoring limitations**: Keyword-based, may miss context; miss conceptual payments discussion
- **Single-pass extraction**: No multi-page articles handled
- **Language**: Mixed English and Chinese comments/metadata in code

## Project Configuration

**Dependencies:**
- `requests` — HTTP requests
- `beautifulsoup4` — HTML parsing
- `urllib.parse` — URL handling

**Environment:**
- `.mcp.json` — MCP server configuration for browser automation (not used by crawler, present for skill setup)
- `.claude/` — Claude Code skill definitions and configuration
- `monitor_progress.sh` — bash monitoring script

**Skill Integration:**
- `market-research-reports` skill available for analyzing crawled blog data
- Requires `research-lookup`, `scientific-schematics`, `generate-image` skills for report generation

## Future Development Considerations

If extending this crawler:
- Add incremental crawling (detect new articles since last run)
- Enhance date extraction for older articles
- Add category/tag extraction from article metadata
- Consider semantic analysis beyond keyword matching
- Support multi-page article handling
- Add export formats (CSV, JSON, database)

## File Organization

```
ripple_doc/
├── CLAUDE.md                    ← This file
├── ripple_crawler.py            ← Main crawler script
├── monitor_progress.sh          ← Progress monitoring script
├── ripple_crawl.log             ← Latest crawl output log
├── ripple_blogs/                ← Output directory
│   ├── 00_README.md             ← Article index & statistics
│   ├── 00_爬虫统计汇总.md        ← Chinese summary (legacy)
│   ├── 01-248_*.md              ← High relevance articles
│   ├── 249-504_*.md             ← Medium relevance articles
│   └── 505+_*.md                ← Low relevance articles
├── .mcp.json                    ← MCP server config
└── .claude/
    └── skills/
        └── market-research-reports/  ← Market research generation skill
```
