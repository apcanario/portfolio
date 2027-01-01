---
id: 141-the-shared-link-of-the-pipeline-page-has-a-broke
type: code
size: S
state: inbox
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when:
claim:
---

# The shared link of the pipeline page has a broken picture

Found 1 January 2027. `og:image` of https://pedrocanario.info/work/pipeline/ is `work/shots/.jpg`, which is a 404. The page has no screens and no `design/root/link-pipeline.jpg`, and the fallback in `tools/build.py` (`link_picture(...) or ...`) then makes an address with no name. Repair: fall back to `link.png`, or make the picture (item 133).
