# Token Formats and Locations

Read this at Inputs (to find an existing system) or at Establish step 3 (to choose a format). These are common forms, not requirements. Use whatever the project already uses.

| Form | Typical location | Notes |
|---|---|---|
| CSS custom properties | `:root { --color-text: … }` in `tokens.css`, `variables.css`, or `theme.css` | Themes are often `[data-theme="dark"]` or `@media (prefers-color-scheme: dark)` overrides |
| Preprocessor variables | `_variables.scss`, `variables.less` | Compiled away, so themes need maps or CSS custom properties |
| JSON or YAML token files | `tokens/*.json` | The Design Tokens Community Group (DTCG) format uses `$value` and `$type` keys (https://www.designtokens.org/). A build tool may transform these files per platform. |
| JS or TS theme objects | `theme.ts`, a styled-system or CSS-in-JS theme, utility-framework configuration | Look for a theme provider in the application root |
| Utility-class framework configuration | Framework configuration file or CSS `@theme` blocks | Tokens are the configured scale; arbitrary values (`[#123456]`) count as hardcoded |
| Android resources | `res/values/colors.xml`, `dimens.xml`, `themes.xml`; Compose `Color.kt` and `Theme.kt` | Night-mode resources live in `values-night/` |
| Apple platforms | Asset catalogues (`*.xcassets` colour sets), Swift `extension Color` or `UIColor` | Appearance variants live in the colour set's `Contents.json` |
| Flutter | `ThemeData`, `ColorScheme`, `ThemeExtension` classes | Check for both light and dark `ThemeData` |
| Design tool | Variables and styles in the design tool | Optional. Code is the source of truth unless the project says otherwise. |

## Token tiers

```
primitive   blue-600 = #1a56db            (raw palette; never used directly by components)
semantic    color.action.primary = {blue-600}   (role; themes remap this tier)
component   button.primary.bg = {color.action.primary}  (only when a component must diverge)
```

Naming: `<category>.<role>.<variant>.<state>`, for example `color.text.danger.hover`, written in whatever separator style the project already uses. Keep the scales small. Five to seven spacing steps cover most products.
