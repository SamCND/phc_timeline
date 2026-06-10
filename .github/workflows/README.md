# The AI Transition Explorer

An interactive thought experiment exploring how different countries might navigate AI-driven economic and social transformation.

Five countries. Nine decisions each. Eleven possible futures. One globe.

## Quick Start

```bash
# Install dependencies
npm install

# Start dev server (hot reload at localhost:5173)
npm run dev

# Production build (outputs to dist/)
npm run build

# Preview production build locally
npm run preview
```

**Requirements:** Node.js 18+

## Project Structure

```
ai-transition-explorer/
├── src/
│   ├── main.jsx              # React entry point
│   ├── App.jsx               # Root component
│   ├── globe-poc.jsx          # Globe rendering, interaction, calculation logic
│   ├── journey-data.js        # Content data module (auto-generated)
│   └── index.css              # Global styles
├── content/
│   ├── ai-transition-content.xlsx   # ✏️  Editable content source
│   ├── build_all.py                 # Generates spreadsheet + data module
│   └── xlsx_to_json.py             # Spreadsheet → JSON converter
├── public/
│   ├── land-50m.json          # TopoJSON world geography (for offline)
│   └── fonts/                 # Self-hosted JetBrains Mono (for offline)
├── index.html
├── package.json
└── vite.config.js
```

## Content Editing

All text content lives in `content/ai-transition-content.xlsx`. The spreadsheet has 8 sheets:

| Sheet | Contents |
|-------|----------|
| Countries | Names, labels, population, employment figures |
| Themes | One-line country taglines per era |
| Briefings | Context narratives shown before each journey |
| Nodes | Decision node titles, subtitles, situation text |
| Options | All 180 A/B/C/D choices: labels, descriptions, consequences |
| Outcomes | The 11 possible endpoints with narratives |
| Base Scores | Starting score affinities per country |
| Weights | How each choice shifts outcome probabilities |

### Editing workflow

1. Open `content/ai-transition-content.xlsx` in Excel, Numbers, or Google Sheets
2. Edit text in any cell
3. Regenerate the data module:

```bash
# From project root:
npm run content

# Or manually:
cd content
python build_all.py
cp journey-data.js ../src/journey-data.js
```

4. The dev server hot-reloads with your changes. No code edits needed.

### Content IDs

Every piece of content has a unique ID following the pattern:
- `jp_2036_n1` — Japan, 2036, Node 1
- `jp_2036_n1_A` — Japan, 2036, Node 1, Option A
- Countries: `jp` (Japan), `de` (Germany), `au` (Australia), `us` (US), `cn` (China)

## Offline / Exhibition Deployment

For standalone deployment without internet (exhibitions, conferences, classrooms):

### 1. Bundle the TopoJSON locally

Download and place in `public/`:
```bash
curl -o public/land-50m.json https://cdn.jsdelivr.net/npm/world-atlas@2/land-50m.json
```

The app tries `./land-50m.json` first, falls back to CDN.

### 2. Self-host the font

Download JetBrains Mono and place the variable `.woff2` file in `public/fonts/`. The `index.html` already references this path.

### 3. Build

```bash
npm run build
```

The `dist/` folder is a completely self-contained static site. Serve from any HTTP server, USB stick, or even `file://` protocol.

```bash
# Quick local server for testing:
npx serve dist

# Or Python:
cd dist && python -m http.server 8000
```

## Architecture

**Separation of concerns:**

- `globe-poc.jsx` (33KB) — Three.js globe rendering, React UI, interaction handling, outcome calculation engine. No content strings.
- `journey-data.js` (71KB) — All text content, outcome scores, and weights. Auto-generated from spreadsheet. Never edit directly.
- `ai-transition-content.xlsx` (51KB) — Single source of truth for all content. Edit here.

**Rendering config** (colour palettes, era transitions, satellite counts, connection arcs) stays in the JSX since it's visual logic, not content.

## Countries

| Country | Status | Unique Nodes |
|---------|--------|--------------|
| Japan | ✅ Complete | Care Robot, Immigration Threshold, Demographic Choice |
| Germany | ✅ Complete | Mittelstand, European Question, Generational Question |
| Australia | ✅ Complete | Resources, Strategic (US/China), Pacific, Immigration |
| United States | ✅ Complete | Federal, Control, China, Global Leadership, Democracy |
| China | ✅ Complete | Party, Control, America, Global Position, Governance |
| France | 🔲 Planned | — |
| Brazil | 🔲 Planned | — |
| Nigeria | 🔲 Planned | — |
| India | 🔲 Planned | — |

## Tech Stack

- **React 18** — UI framework
- **Three.js** — 3D globe rendering
- **Vite** — Build tool and dev server
- **openpyxl** (Python) — Spreadsheet generation/reading

## License

Content and code are proprietary. All rights reserved.
