I audited the design system and it is only partly consistent. The token layer is a good start, but components use it unevenly. Dark mode is mostly unfinished. The biggest problems are a duplicate, inaccessible button and colour-contrast failures in both themes. I didn't change any code.

**Scope:** the React + CSS web components in `src/`. I worked from the code only; there's no design-tool access.

**Summary:** the system has 19 tokens and 5 components, with a light theme and a dark theme.
- **Tokens:** 7 raw palette colours, 7 role colours (text, surface, border, action, danger), 4 spacing steps and 1 corner radius. There are no component-level tokens.
- **Components:** `Button`, `PrimaryButton`, `Input`, `Card` and `Alert`. `Card` and `Alert` are CSS only, with no component file.
- **Dark theme:** it overrides only 3 of the 7 role colours, and with raw hex values rather than palette tokens.
- **Missing token categories:** typography, shadow, motion, z-index and breakpoints.

## Findings

**1. [High] Contrast failures**
| Pair | Where | Theme | Ratio | Needs |
|---|---|---|---|---|
| `--color-text-secondary` (#9ca3af) on white | `Card.css:8`, 13px text | light | **2.54:1** | 4.5:1 |
| `--color-danger` (#dc2626) on #fef2f2 | `Alert.css:2` | light | **4.41:1** | 4.5:1 |
| Input border `--color-border-default` on surface | `Input.css:1` (the border is the only visible edge of the field) | light / dark | **1.24:1** / **1.72:1** | 3:1 |
| Focus colour #1a56db on #111827 | `Button.css:9` focus ring, `Input.css:2` focus border | dark | **2.87:1** | 3:1 |

These pairs pass: primary text in both themes (17.74:1 and 16.98:1), white on primary buttons (6.18:1, 8.72:1 on hover), secondary text in dark (6.99:1), and focus in light (6.18:1).

Two of these failures are in the core greys. Changing them alters the palette, so that's a product call for you or the brand owner.

**2. [High] `PrimaryButton` duplicates `Button` and is not accessible**
- It does the same job: `kind="solid"` equals `variant="primary"`, and `big` equals `size="lg"`.
- `PrimaryButton.tsx:7` renders a clickable `<div>`. It can't be reached with the keyboard, has no button role and no focus style, and has no disabled state.
- Every value in `PrimaryButton.css` is hardcoded.
- Its props don't match `Button`'s (`kind`/`big`/`onPress` versus `variant`/`size`/`onClick`).
- The design notes say it was added for the marketing pages.
- **Proposed plan:**
  1. Add an `outline` variant to `Button`.
  2. Move the marketing call sites over to `Button`.
  3. Mark `PrimaryButton` deprecated.
  4. Remove it only once you approve.

  The outline style will look slightly different on shipped marketing pages, so someone should check those screens visually.

**3. [High] Hardcoded colours: 10 in 5 files, 7 distinct values.** Six of them already have a token:
- #1a56db ×4 → `--color-action-primary`, in `Input.css:2` and `PrimaryButton.css:2-3`
- #1e40af ×1 → `--color-action-primary-hover`, in `Button.css:7`
- #e5e7eb ×1 → `--color-border-default`, in `Card.css:3`. This one breaks dark mode: the light border stays on the dark card (14.33:1, a harsh outline).

Four have no token yet:
- #fff (`PrimaryButton.css:2`) needs a role token such as `--color-text-on-action`. `Button.css:6` also uses the raw `--white` palette token directly.
- #fef2f2 and #fecaca (`Alert.css:2`) need danger background and border tokens. As written, the alert never adapts to dark mode.
- rgba(0,0,0,0.1) (`Card.css:6`) needs a shadow token.

**4. [Medium] Dark theme is incomplete.** `--color-action-primary`, its hover colour, `--color-text-secondary` and `--color-danger` have no dark values. Danger text on the dark surface is 3.67:1, which fails for body text. The dark overrides are hex values (#f9fafb, #374151, #111827) rather than palette tokens.

**5. [Medium] Hardcoded sizes and spacing: 22 length values.** 9 of them are 1–3px borders, outlines and shadow offsets, which is low priority. The other 13 matter:
- **Spacing that maps to existing tokens:** 16px → `--space-4` (`Card.css:5`, `PrimaryButton.css:1`), 8px → `--space-2` (`PrimaryButton.css:1`), 12px → `--space-3` (`Button.css:11`, `PrimaryButton.css:4`).
- **Radius:** 6px → `--radius-md` (`PrimaryButton.css:1`).
- **No token exists:** 24px spacing (`Button.css:11`, `PrimaryButton.css:4`), and an 8px radius in `Card.css:4` that drifts from the 6px token.
- **Font sizes 13, 14 and 16px:** these are in `Button.css:4,11`, `Card.css:8` and `PrimaryButton.css:1`, and there's no type scale. Group these into a small scale rather than adding one token per value.

**6. [Medium] Missing states.**
- **`Input`:** `Input.css:2` removes the focus outline and only changes the border colour. It has no disabled or error state, and no props for a label, `id`, `aria-invalid` or `disabled`.
- **`Button`:** it has no active or loading state, and the secondary variant has no hover. `Button.tsx` outputs `btn--sm` and `btn--md` classes that `Button.css` never defines, so small and medium buttons look the same.
- **`Alert`:** it has only a danger variant. With no component file, nothing guarantees `role="alert"` or `role="status"`.

**7. [Low] API inconsistency across siblings.** Event names differ: `onClick`, `onPress`, and an `onChange` that passes a value instead of the event. `Input` has no `size` or `disabled` props to match `Button`.

**8. [Low] Documentation.** Only `docs/DESIGN_NOTES.md` exists, and it is two lines. `package.json` has Storybook and Vitest scripts, but the repo has no stories and no tests. No component documents its purpose, props, states or accessibility.

## Recommended order
1. Decide on the contrast fixes for `--color-text-secondary` and the border/danger colours, and on a dark focus colour.
2. Finish the dark-theme role tokens and add the missing ones (text on action, danger background and border, shadow).
3. Swap the six hardcoded colours that already have tokens.
4. Merge `PrimaryButton` into `Button` with a deprecation step.
5. Fix `Input`'s focus and states, and define the `Button` sm/md sizes.
6. Add a small type scale and a 24px spacing step, then add stories and docs.

**Not checked:**
- How often each component is used: the repo has no screens that use them, so I assumed they're used in another repo.
- Rendered visuals and design-tool sources.
- Platforms other than web.
- Accessibility beyond tokens and components.
