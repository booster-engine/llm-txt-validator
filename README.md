# LLM.txt Validator

Validate your `llms.txt` file for **AI Visibility** best practices.

LLM.txt is a machine-readable file that helps AI systems (ChatGPT, Google AI Overview, Perplexity) understand your website. This tool checks if your LLM.txt file follows the recommended format and structure.

## Quick Start

```bash
# Validate a URL
python llm_txt_validator.py https://booster-engine.pl/llms.txt

# Validate a local file
python llm_txt_validator.py ./llms.txt

# JSON output
python llm_txt_validator.py https://example.com/llms.txt --json

# Score only
python llm_txt_validator.py https://example.com/llms.txt --quiet
```

## Installation

```bash
git clone https://github.com/booster-engine/llm-txt-validator.git
cd llm-txt-validator
pip install requests  # optional, for URL validation
```

No other dependencies required. Works with Python 3.8+.

## What It Checks

### Validation Rules (15 rules)

| Rule | Description | Severity |
|------|-------------|----------|
| R01 | File must not be empty | ❌ Critical |
| R02 | File must use UTF-8 encoding | ❌ Critical |
| R03 | File must not exceed 100KB | ❌ Fail |
| R04 | File must have a title (`#`) | ❌ Critical |
| R05 | File must have a description (`>`) | ❌ Fail |
| R06 | File must have at least one section (`##`) | ❌ Critical |
| R07 | File must not contain HTML tags | ❌ Fail |
| R08 | File must not contain JavaScript | ❌ Fail |
| R09 | Title should not exceed 100 chars | ⚠️ Warning |
| R10 | Description should not exceed 500 chars | ⚠️ Warning |
| R11 | File should have at least 100 chars of content | ⚠️ Warning |
| R12 | File should contain links | ⚠️ Warning |
| R13 | Sections should have content | ⚠️ Warning |
| R14 | No excessive blank lines | ⚠️ Warning |
| R15 | File should be at `/llms.txt` path | ⚠️ Warning |

### Best Practices (5 checks)

| Check | Description |
|-------|-------------|
| BP01 | Include a Products/Services section |
| BP02 | Include a Topics/Expertise section |
| BP03 | Include a Links section with website URL |
| BP04 | Keep file between 500–2000 words |
| BP05 | Use consistent entity naming |

## Example Output

```
============================================================
  LLM.txt Validator — by Booster Engine
============================================================
  Source: https://booster-engine.pl/llms.txt

  ℹ️  INFO: File size: 1,245 bytes
  ℹ️  TITLE: Booster Engine
  ℹ️  SECTIONS: 4 sections found
  ℹ️    →: Products
  ℹ️    →: Topics
  ℹ️    →: Links
  ℹ️    →: Contact
  ℹ️  WORDS: 312 words

  ✅ PASSED (14)
     R01: File must not be empty
     R02: File must use UTF-8 encoding
     ...

  ⚠️  WARNINGS (2)
     BP04: Keep file between 500-2000 words (current: 312 words)
     BP05: Use consistent entity naming

────────────────────────────────────────────────────────────
  Score: 88/100  |  Status: ✅ VALID
  Passed: 14  |  Warnings: 2  |  Failed: 0
────────────────────────────────────────────────────────────
```

## LLM.txt Format

A valid LLM.txt file should follow this structure:

```text
# Your Company Name

> One-line description of your company and what you do.

## Products

- Product A: Short description
- Product B: Short description

## Topics

- Topic 1: What you're an expert in
- Topic 2: Related expertise area

## Links

- Website: https://your-website.com
- Documentation: https://your-website.com/docs/
- Blog: https://your-website.com/blog/
```

## Use Cases

- **Ecommerce stores** — validate your store's LLM.txt before going live
- **SEO agencies** — audit clients' AI Visibility setup
- **CI/CD pipelines** — add LLM.txt validation to your deployment checks
- **Content teams** — ensure structured, AI-readable content

## Related Projects

- [AI Readiness Scanner](https://github.com/booster-engine/ai-readiness-scanner) — Full website AI readiness check
- [Crawl Budget Analyzer](https://github.com/booster-engine/crawl-budget-analyzer) — Analyze crawl budget efficiency
- [Semantic Entity Checker](https://github.com/booster-engine/semantic-entity-checker) — Check JSON-LD & Open Graph

## What is AI Visibility?

AI Visibility is the ability of a brand to be cited, recommended, and referenced by AI systems — ChatGPT, Google AI Overview, Perplexity, and other answer engines. A well-structured LLM.txt file is one of the key signals for AI Visibility.

## Website

🌐 [booster-engine.pl](https://booster-engine.pl)
🔍 [AI Readiness Scanner](https://booster-engine.pl/narzedzia/ai-readiness-scanner/)
✅ [LLM.txt Validator](https://booster-engine.pl/narzedzia/llm-txt-validator/)
📊 [Crawl Budget Analyzer](https://booster-engine.pl/narzedzia/crawl-budget-analyzer/)
🧩 [Semantic Entity Checker](https://booster-engine.pl/narzedzia/semantic-entity-checker/)
🚀 [AI Visibility Booster](https://booster-engine.pl/ai-visibility-booster)
📖 [Słownik SEO](https://booster-engine.pl/slownik-seo/)

## License

MIT License — free to use, modify, and distribute.
