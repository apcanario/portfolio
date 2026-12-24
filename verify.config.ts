// The built site, checked by the shared rule pack (apcanario/toolkit, verify/; pinned in package.json).
//     python3 tools/build.py && npm ci && npm run verify
// VERIFY_CHROMIUM=<path> uses a Chromium that is already installed. The site's config is in verify.spec.ts.
import { verifyConfig } from 'toolkit/verify';

// A page's test may take 90 s (Playwright's own limit is 30 s). The contrast of each text is measured at five widths, by two
// theme paths, with each fold closed and open: /stack/ has 4,466 such texts and /about/ 898. /stack/ took 29.5 s and more on
// a runner on 24 December 2026, and a runner can be half as fast as another. No check, page or width depends on this number.
export default verifyConfig({ testDir: '.', testMatch: 'verify.spec.ts', workers: 4, timeout: 90_000 });
