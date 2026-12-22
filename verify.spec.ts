// What the rule pack checks here. Its exemptions are the comment lines of design/theme.css (@scroll, @clamp, @min,
// @rhythm), read from site/theme.css.
import { RULE_NAMES, verifySite } from 'toolkit/verify';

verifySite({
  base: process.env.VERIFY_SITE ?? 'site',   // another built folder: VERIFY_SITE=<folder> npm run verify
  themeSwitch: { selector: '.theme-switch', attribute: 'data-theme' },
  thresholds: { rhythm: 16, chainMax: 260 },
  scroll: ['.screens'],   // /systems/ with the switchboard on (row PF5): design/switchboard.css is not in theme.css
  knockout: 'svg.topo text',
  // `targets` is left out until Pedro reviews the buttons (docs/BACKLOG.md, Proposed rows)
  rules: RULE_NAMES.filter((r) => r !== 'targets'),
});
