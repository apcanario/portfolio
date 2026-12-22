// The built site, checked by the shared rule pack (apcanario/toolkit, verify/; pinned in package.json).
//     python3 tools/build.py && npm ci && npm run verify
// VERIFY_CHROMIUM=<path> uses a Chromium that is already installed. The site's config is in verify.spec.ts.
import { verifyConfig } from 'toolkit/verify';

export default verifyConfig({ testDir: '.', testMatch: 'verify.spec.ts', workers: 4 });
