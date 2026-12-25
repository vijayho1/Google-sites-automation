# Google Sites Automation Suite

A production-grade, end-to-end automation framework and AI-driven architecture for Google Sites built with Playwright, Python, and Pydantic.

---

## 🏛️ Target Architecture

The framework separates high-level AI planning and asset synthesis from deterministic Google Sites rendering:

```text
                    USER
                      │
          prompt + source material
                      │
                      ▼
              ┌───────────────┐
              │ AI ANALYZER   │ (ai/analyzer.py)
              └───────┬───────┘
                      │ ContentUnderstanding
                      ▼
              ┌───────────────┐
              │  AI PLANNER   │ (ai/planner.py)
              └───────┬───────┘
                      │
             ┌────────┴─────────┐
             │                  │
             ▼                  ▼
       SiteDefinition        AssetPlan (List[AssetRequest])
             │                  │
             │        ┌─────────┼──────────┐
             │        │         │          │
             │        ▼         ▼          ▼
             │      Charts    Graphs   Circuits / Code / Diagrams
             │        │         │          │
             │        ▼         ▼          ▼
             │      Chart     Graph     Circuit / Code / Diagram
             │     Provider  Provider   Providers
             │        │         │          │
             │        └─────────┼──────────┘
             │                  ▼
             │             AssetManager (assets/manager.py)
             │                  │ (resolves asset_id -> local filesystem path)
             └──────────┬───────┘
                        ▼
                   VALIDATION (validation/validator.py)
                        │ (Strict Pydantic schema & semantic checks)
                        ▼
                 SITE BUILDER (site_builder.py)
                        │
                        ▼
                    PLAYWRIGHT (renderer/*)
                        │
                        ▼
                  GOOGLE SITES
```

> **Design Principle:** The AI decides **WHAT** should exist. Providers decide **HOW** an asset is created or acquired. The deterministic Playwright engine decides **HOW** it is rendered into Google Sites.

---

## 📂 Repository Structure

```
google-sites-automation/
├── ai/                           # AI Planning & Ingestion Layer
│   ├── analyzer.py               # Stage A: Content Understanding extractor
│   ├── planner.py                # Stage B: SiteDefinition & AssetPlan planner
│   └── prompts.py                # LLM system and user prompt templates
├── models/                       # Formal Pydantic Data Models (Source of Truth)
│   ├── enums.py                  # Strict enums for themes, buttons, sections, etc.
│   ├── elements.py               # Canvas elements & semantic content blocks
│   ├── site.py                   # SiteDefinition, Pages, Headers, Footers
│   └── assets.py                 # AssetRequest, AssetResult, AssetManifest
├── validation/                   # Strict Validation Layer
│   └── validator.py              # CLI and programmatic validation with error paths
├── assets/                       # Asset Management & Generation Pipeline
│   ├── manager.py                # AssetManager coordinating lifecycle & resolution
│   ├── generated/                # Output directory for synthesized images/assets
│   └── providers/                # Pluggable asset generation/acquisition providers
│       ├── base.py               # AssetProvider abstract base class
│       ├── chart.py              # Statistical charts via Matplotlib
│       ├── graph.py              # Math function plots via NumPy & Matplotlib
│       ├── code.py               # Syntax-highlighted code images via Pygments
│       ├── circuit.py            # Schematic diagrams & wiring interfaces
│       ├── diagram.py            # Flowcharts & system architecture diagrams
│       └── web_image.py          # Direct URL fetcher & safe offline placeholder
├── renderer/                     # Deterministic Playwright Rendering Engine
│   ├── builder.py                # Master JSON dispatcher & canvas builder
│   ├── buttons.py                # CTA buttons (Filled, Outlined, Text)
│   ├── embeds.py                 # Embed by URL & custom HTML/JS code
│   ├── images.py                 # Standalone images (Upload, Alt text, Crop)
│   ├── sections.py               # Sections, Dividers, Spacers & Backgrounds
│   ├── header.py                 # Page Title, Header Types & Site Branding
│   ├── footer.py                 # Global Site Footer & Page Visibility
│   ├── widgets.py                # Social Links, TOC, Carousel, YouTube, Maps
│   ├── themes.py                 # Theme selection, Color presets & Hex
│   ├── text.py                   # Typography & Substring TreeWalker formatting
│   └── pages.py                  # Page hierarchy automation
├── content_blocks.py             # Pre-built Google Sites layout blocks (1–6)
├── collapsible.py                # Collapsible Accordion group automation
├── generate_schema.py            # Generates site_schema.json from Pydantic models
├── validate_site.py              # CLI validation utility
├── site_builder.py               # End-to-end JSON site builder CLI
├── site_schema.json              # Strict generated JSON Schema (Draft 2020-12)
├── portfolio.json                # Verified example portfolio definition
├── maths540_variant_modern.json  # Verified example multi-page course definition
└── tests/                        # Comprehensive unit & integration test suite
    ├── test_models.py
    ├── test_validation.py
    ├── test_assets.py
    ├── test_providers.py
    ├── test_content_blocks_mapping.py
    ├── test_backward_compatibility.py
    └── test_ai_pipeline.py
```

---

## 🚀 Quickstart & Usage

### 1. Validate a Site Definition
Ensure a JSON site definition conforms strictly to the schema before running Playwright:
```bash
# Human-readable report
./.venv/bin/python validate_site.py portfolio.json

# Machine-readable JSON error output
./.venv/bin/python validate_site.py portfolio.json --json-output
```

### 2. AI Site Builder (End-to-End Pipeline)
Generate a complete, validated Google Site with automatic graph, chart, and Tinkercad circuit synthesis:
```bash
# Dry-run: Analyze, plan, generate assets, and validate without launching browser
./.venv/bin/python ai_builder.py \
  --prompt "Create an educational website for this electronics project" \
  --source scratch/sample_project_report.md \
  --dry-run

# Live render: Full pipeline through Playwright into Google Sites
./.venv/bin/python ai_builder.py \
  --prompt "Create an educational website for this electronics project" \
  --source scratch/sample_project_report.md
```

### 3. Build a Site from JSON or Engineering PDF
Executes validation, resolves all assets, and renders the site into Google Sites:
```bash
# Render from JSON into a fresh blank site
./.venv/bin/python site_builder.py --json digital_electronics_twsl_site.json

# Render directly into an existing Google Site URL
./.venv/bin/python site_builder.py --json digital_electronics_twsl_site.json \
  --site-url "https://sites.google.com/d/13E_WQSWJkzQYOC5v0YyfVwR9lRDN8ndc/p/1U_lvsjuliItt3F6c8RpNXTmIE_tlpZnV/edit"

# Render directly from an engineering scanned PDF
./.venv/bin/python site_builder.py --pdf "/home/vijay/Downloads/ACE Scanner_20260928.pdf"
```

### 4. Interactive Google Account Login & Profile Management
Log into a new or secondary Google account to persist cookies and 2FA session:
```bash
# Standalone login helper
./.venv/bin/python login.py --url "https://sites.google.com/d/13E_WQSWJkzQYOC5v0YyfVwR9lRDN8ndc/p/1U_lvsjuliItt3F6c8RpNXTmIE_tlpZnV/edit"

# Or initiate login directly during site build
./.venv/bin/python site_builder.py --login \
  --site-url "https://sites.google.com/d/13E_WQSWJkzQYOC5v0YyfVwR9lRDN8ndc/p/1U_lvsjuliItt3F6c8RpNXTmIE_tlpZnV/edit"
```

### 5. Generate the Strict JSON Schema
Whenever Pydantic models in `models/` are updated, regenerate `site_schema.json`:
```bash
./.venv/bin/python generate_schema.py
```

### 5. Run the Test Suite
```bash
./.venv/bin/pytest
```

---

## 🧩 Element & Content Block Support

| Element | Description | Module | Key Functions / Model |
|---|---|---|---|
| **Buttons** | CTA buttons (Filled, Outlined, Text) | `renderer/buttons.py` | `ButtonElement`, `insert_button`, `set_button_style` |
| **Embeds** | Raw HTML/CSS/JS widgets & URL embeds | `renderer/embeds.py` | `EmbedCodeElement`, `EmbedUrlElement`, `insert_embed_code` |
| **Images** | Standalone uploads, alt text, uncrop, captions | `renderer/images.py` | `ImageElement`, `insert_image_upload`, `adjust_image_aspect_ratio` |
| **Sections** | Style 1, 2, 3 shades, dividers, spacers | `renderer/sections.py` | `SectionConfig`, `set_section_shade`, `insert_spacer` |
| **Header** | Banner, Cover, Title Only, branding name | `renderer/header.py` | `HeaderConfig`, `set_header_type`, `set_site_name` |
| **Footer** | Global site footer & background palettes | `renderer/footer.py` | `FooterConfig`, `add_footer`, `set_footer_style` |
| **Widgets** | Social Links, Table of Contents, Carousel, YouTube, Maps | `renderer/widgets.py` | `TOCElement`, `SocialLinksElement`, `insert_social_links` |
| **Themes** | Presets (Vision, Aristotle, Simple, etc.), custom hex colors | `renderer/themes.py` | `ThemeConfig`, `select_theme`, `set_theme_color` |
| **Pages** | Top-level pages, nested subpages, tree navigation | `renderer/pages.py` | `PageConfig`, `create_page`, `create_subpage` |
| **Content Blocks** | Pre-built layouts 1 through 6 | `content_blocks.py` | `ContentBlockElement`, `insert_content_block` |
| **Typography** | Rich formatting, bold, italic, fonts, sizes, colors | `renderer/text.py` | `TextElement`, `FormattingRule`, `format_phrase` |

---

## 🎨 Asset System: Graphs, Charts & Tinkercad Circuits

The AI plans assets semantically using `asset_id` (e.g. `"asset_id": "soil_sensor_circuit"`). The `AssetManager` resolves each asset using dedicated providers:

1. **Graphs & Charts**:
   * **`GraphProvider` (`assets/providers/graph.py`)**: Renders mathematical functions (e.g. `y = sin(x)`, `y = x^2`, `y = 2x + 3`) via NumPy and Matplotlib into clean PNGs.
   * **`ChartProvider` (`assets/providers/chart.py`)**: Renders statistical and metric charts (line, bar, pie, scatter) using Matplotlib.

2. **Tinkercad Circuits**:
   * **`TinkercadProvider` (`assets/providers/tinkercad.py`)**: Dedicated provider targeting Autodesk Tinkercad Circuits.
   * **Output**: Preserves both the semantic netlist (`assets/generated/<id>.json`) and a high-resolution breadboard/schematic wiring visual (`assets/generated/<id>.png`).
   * **Wiring & Components**: Accurately maps microcontrollers (Arduino Uno R3, ESP32), sensors (DHT11, Soil Moisture, OLED), and color-coded wires (Red for VCC/5V, Black for GND, Green/Blue for signals).
   * **Isolation**: Browser automation hooks for Tinkercad remain isolated from the Google Sites rendering engine.

---

## 📊 Implementation Status

### ✅ Implemented
* **Deterministic Playwright Renderer**: Complete support for themes, headers, text, buttons, embeds, images, sections, dividers, spacers, footers, widgets, and multi-page hierarchies.
* **Pydantic Data Models (`models/`)**: Single source of truth for `SiteDefinition`, elements, enums, and assets.
* **Formal JSON Schema Generation (`generate_schema.py`)**: Strict schema export into `site_schema.json`.
* **Validation Layer (`validation/`)**: Python API and CLI tool (`validate_site.py`) with exact field-error path reporting.
* **Semantic Content Blocks**: Content blocks 1–6 exposed semantically in `models/elements.py` and mapped directly to `content_blocks.py` in `renderer/builder.py`.
* **Asset Manager & Lifecycle (`assets/manager.py`)**: Stable `asset_id` resolution, lifecycle state tracking (`REQUESTED` -> `READY`), and manifest export.
* **Local Asset Providers**: Fully operational generators for charts, math graphs, code snippets, circuit schematics, diagrams, and image placeholders.
* **Backward Compatibility**: Existing files (`portfolio.json`, `maths540_variant_modern.json`) validate and build seamlessly without modification.
* **Test Suite (`tests/`)**: 23 automated unit and integration tests passing via pytest.

### 🟡 Partially Implemented
* **Web Image Search**: Provider interface and URL fetcher implemented; live web search integration requires configuring external search API keys (`IMAGE_SEARCH_API_KEY`).
* **Circuit Simulators**: Schematic block renderer implemented; SPICE/Ngspice simulation waveform integration hooks are architected but not yet connected to a native SPICE binary.

### 🔵 Planned
* **End-to-End AI CLI (`ai_builder.py`)**: Ingestion pipeline connecting live LLM API calls with multi-modal source documents (PDF, Markdown, DOCX) directly into `ai.analyzer` and `ai.planner`.
