## Design system audit: acme-ui

I read all 11 files: the tokens, 5 components and the design notes. I didn't change anything, since you asked for an audit before the redesign. I couldn't run anything either: `storybook` and `vitest` are listed as scripts in `package.json`, but no dependencies, stories or tests exist.

**Overall:** the foundation is decent but it isn't being followed. There's a clear two-layer token setup (raw colour and size values, plus named "semantic" tokens like `--color-text-primary` built on them). But the components skip it in about half their colour values, the dark theme is only partly covered, and there are two button components that don't agree with each other. As a rough judgment rather than a formal metric, I'd put it at about **50/100**.

### 1. Hardcoded values
| | Literal values in components | Already had a token for the same value |
|---|---|---|
| Colours | 10 (9 hex codes, 1 rgba) | 7 |
| Spacing and corner radius | 8 | 5 |
| Font sizes | 4 (13, 14, 16px) | none, because there are no type tokens |

- `Button.css:7`: the hover colour is written as `#1e40af`, even though `--color-action-primary-hover` holds that exact value. That token is defined and never used.
- `Input.css:2`: the focus colour `#1a56db` duplicates `--color-action-primary`.
- `Card.css:3`: the border `#e5e7eb` duplicates `--color-border-default`, so the card border doesn't change in dark mode.
- `Card.css:4`: a corner radius of `8px`, while the only radius token is 6px (`--radius-md`).
- `Alert.css:2`: the background `#fef2f2` and border `#fecaca` have no token at all.
- `PrimaryButton.css`: every value is hardcoded.
- `Button.css:11` uses a `24px` gap, but the spacing scale stops at 16px (`--space-4`).

### 2. Gaps in the tokens (`src/styles/tokens.css`)
- There are no tokens for typography (fonts, weights, line heights), shadows or motion, and only one radius.
- There are no tokens for alert backgrounds and borders, focus rings, or text that sits on a coloured button. `Button.css` uses the raw `--white` instead.
- The dark theme overrides only 3 of the 7 semantic tokens, and uses raw hex codes (`#f9fafb`, `#374151`) rather than named colour values.
- `--color-text-secondary` (`#9ca3af`) on white has a **2.54:1** contrast ratio, which fails the WCAG AA minimum of 4.5:1. It's used for `.card__meta` text.

### 3. Components
| Component | Variants and sizes | States | Accessibility | Docs |
|---|---|---|---|---|
| Button | primary and secondary; sizes sm, md, lg | hover (primary only), focus, disabled; no pressed or loading state | good focus ring; no `type` attribute, so it acts as a submit button inside forms | none |
| PrimaryButton | solid and outline; `big` | none | **a `<div>` with `onClick`: it can't be reached or used with the keyboard and has no button role** | 1 line |
| Input | none | focus only, and that removes the outline; no error or disabled state | **can't receive a label, id, name or aria attributes** | none |
| Card | CSS only, no component | n/a | n/a | none |
| Alert | CSS only, danger style only | n/a | no `role="alert"`; danger text on its background is **4.41:1**, just under 4.5:1 | none |

There are also real bugs:
- **Button sizes:** `btn--sm` and `btn--md` have no CSS, so `size="sm"` looks exactly like the default.
- **Input in dark mode:** it sets its text to near-white (`#f9fafb`) but never sets a background, so the browser's default white shows through and the typed text is nearly invisible.
- **Focus in dark mode:** the blue focus colour on the dark background is 2.87:1, below the 3:1 that WCAG asks for focus indicators.

### 4. Naming
Button and PrimaryButton are two different conventions for the same job:

| | Button | PrimaryButton |
|---|---|---|
| Variant prop | `variant` (`primary` / `secondary`) | `kind` (`solid` / `outline`) |
| Size prop | `size` | `big` |
| Click handler | `onClick` | `onPress` |
| CSS class style | `btn--primary` | `pbtn-solid` |

The name "PrimaryButton" is also misleading, because it has an outline variant. The design notes say it was added for the marketing pages in 2023, while Button is the app-wide one.

### What to fix first
1. **Settle on one button.** Fold PrimaryButton into Button (outline becomes a variant, `big` becomes `size="lg"`) and move the marketing pages over. Until then, PrimaryButton is a keyboard-accessibility failure.
2. **Fix the dark mode bugs.** Give the Input a background token, switch the Card border to its token, and give the Alert theme-aware tokens.
3. **Fill the token gaps** listed above, then replace the 12 hardcoded values that already have a matching token.
4. **Fix the contrast failures:** `--color-text-secondary` on white and the Alert text.
5. **Complete the components:** sm/md button sizes, a `type` attribute, secondary hover, and pressed/loading states on Button; label, aria, error and disabled support on Input; real components for Card and Alert.
6. **Add some docs:** Storybook is listed in `package.json` but there are no stories.

Decision for you: should PrimaryButton be merged into Button or kept as a separate marketing component? I've recommended merging, but that's a product call.
