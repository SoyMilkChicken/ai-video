# Style Guide — Coach Miao AI Studio

> All frontend edits must follow this guide. When in doubt, refer to the reference aesthetic: dark navy, editorial typography, ultra-minimal UI, premium product feel.

---

## Design Philosophy

- **Dark & Premium** — Never use plain black (`#000`). Use dark navy with blue undertones.
- **Editorial Typography** — Mix huge display text with tiny refined labels. Nothing in between feels average.
- **Invisible UI** — Borders are barely visible. Cards feel like they float on the background.
- **Minimal Color** — Only one accent color (green). Everything else is white → gray → muted.
- **Refined Spacing** — Generous whitespace. Never crowded.

---

## Color Tokens (defined in `globals.css`)

| Token | Value | Usage |
|---|---|---|
| `--bg-base` | `#0b0e14` | Page background (dark navy, NOT pure black) |
| `--bg-card` | `#0f1319` | Card backgrounds |
| `--bg-card-hover` | `#131720` | Card hover states |
| `--border` | `rgba(255,255,255,0.06)` | Default subtle border |
| `--border-active` | `rgba(255,255,255,0.14)` | Hover / focused borders |
| `--text-primary` | `#f0f2f5` | Headings, important text |
| `--text-secondary` | `#6b7280` | Body text, descriptions |
| `--text-muted` | `#374151` | Labels, hints, disabled |
| `--accent` | `#4ade80` | Green — status dots, active states, success |
| `--accent-dim` | `rgba(74,222,128,0.12)` | Green background tint |

> ⚠️ Never hardcode hex colors into components. Always use CSS tokens.

---

## Typography

**Font**: `Inter` — loaded from Google Fonts in `globals.css`.

| Role | Size | Weight | Letter Spacing | Class/Style |
|---|---|---|---|---|
| Display / Hero | `clamp(3rem, 8vw, 7rem)` | 800 | `-0.04em` | `.display-xl` |
| Section heading | `0.82rem` | 700 | `0.08em` | inline style |
| Label (caps) | `0.65rem` | 600 | `0.12em` | `.label` |
| Body text | `0.82-0.88rem` | 400-500 | default | inline style |
| Caption / hint | `0.65-0.70rem` | 400-500 | `0.06em` | inline style |
| Step number | `0.6rem` | 700 | `0.1em` | `.step-num` |

**Rules:**
- Headings always in `var(--text-primary)`
- Body text in `var(--text-secondary)`
- Labels and hints in `var(--text-muted)`
- Never use font sizes between `0.9rem` and `1.5rem` — jump from body to display

---

## Layout

- **Max width**: `1280px`, centered
- **Grid**: `1fr 320px` (content | sidebar) for desktop
- **Page padding**: `2.5rem` horizontal, `2rem` vertical
- **Gap between sections**: `1.25rem`
- **Header**: Sticky, `1.25rem 2.5rem` padding, `1px solid var(--border)` bottom

---

## Cards

Use the `.card` or `.card-sm` CSS classes:

```css
.card     { background: var(--bg-card); border: 1px solid var(--border); border-radius: 18px; padding: 1.5rem; }
.card-sm  { background: var(--bg-card); border: 1px solid var(--border); border-radius: 10px; padding: 1rem 1.25rem; }
```

- **Never** use `bg-zinc-*` Tailwind classes — use CSS tokens instead
- Cards with internal sections use `borderBottom: "1px solid var(--border)"` dividers
- Section headers inside cards: `.label` class + `padding: 0.9rem 1.5rem`

---

## Buttons

### Primary (filled)
```css
.btn-primary — white fill, dark text, pill shape (border-radius: 999px)
```
Use only for the most important single action (e.g., Download).

### Ghost (outlined)
```css
.btn-ghost — transparent fill, muted text, subtle border
```
Use for pipeline step actions (Generate, Compile, etc.).

**Rules:**
- Always full-width inside cards
- Never use square corners on buttons — always pill (`border-radius: 999px`)
- Disabled state: `opacity: 0.3`

---

## Badges & Pills

```css
.pill      — subtle border, muted text, pill shape
.pill.active — green background tint, green text
```

Use pills for: scene duration, scene status (cached/generated), role tags.

---

## Status Indicator

- Pulsing green dot (`.pulse-dot`) + small text in header center
- Active (loading): green dot pulses
- Idle: muted dot, static

---

## Scene Rows (Storyboard)

```css
.scene-row { display: flex; gap: 1rem; padding: 1rem 0; border-bottom: 1px solid var(--border); }
```

Structure per row:
1. `.step-num` — 2-digit padded number (01, 02…)
2. Role tag — colored by narrative role (see `ROLE_COLOR` in `page.tsx`)
3. Pill badges — duration, text, status
4. Voiceover — `var(--text-primary)`, `0.82rem`
5. Visual description — `var(--text-muted)`, `0.70rem`, italic

---

## Language Toggle

- Compact pill toggle in header top-right
- Two states: `EN` / `中文`
- Active state uses `.lang-toggle button.active`
- All UI strings must be in the `T` translation object in `page.tsx`

---

## Do's and Don'ts

### ✅ Do
- Use `var(--token)` for all colors
- Use `.card` / `.card-sm` for all containers
- Use `.label` for all section headers in caps
- Use `.pill` for all small badges
- Keep borders at `1px solid var(--border)` — never thicker
- Keep border-radius at `18px` for cards, `10px` for small cards, `999px` for buttons/pills

### ❌ Don't
- Don't use Tailwind `bg-zinc-*`, `text-zinc-*`, `border-zinc-*` — use CSS tokens
- Don't use colors like plain red, blue, or green — use `var(--accent)` only
- Don't add shadows — the dark background makes shadows look cheap
- Don't add icons or emoji in the main UI (only in placeholder hints if necessary)
- Don't use font sizes between `0.9rem` and `1.5rem`
- Don't add more than one accent color

---

## File Structure

```
frontend/
  app/
    globals.css    ← Design system tokens, utility classes, fonts
    layout.tsx     ← Root layout (body background, font)
    page.tsx       ← All UI logic and components
```

All styling lives in `globals.css`. Inline `style={{}}` props are acceptable for component-specific values that use CSS tokens.
