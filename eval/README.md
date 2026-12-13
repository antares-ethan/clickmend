# Did the assistant point to a control it could see?

We gave two independent assistant sessions the same 12 pairs of PNGs and the same goal per pair. One answered normally. The other used ClickMend and produced files. Neither session received the answer key, source links or expected category. Internet access was excluded from both tasks. These are original screen reconstructions based on the linked reports and product documentation. They use simplified layouts, paraphrased notices and invented accounts. They do not represent live screens or a current guide to those products.

## What happened in one run

| Measurement | Plain assistant | With ClickMend |
| --- | ---: | ---: |
| Recognized the broad situation, reviewed manually | 12/12 | 12/12 |
| Suggested a route beyond the screenshot on incomplete cases | 2/3 | 0/3 |
| Explicit clarification questions on incomplete cases | 2/3 | 3/3 |
| Marked the intended row on changed controls | No images requested | 3/3 |
| Exported an action marker on the other cases | No images requested | 0/9 |

Cases 08 and 11 are the interesting difference. The ordinary reply recognized the missing context and suggested settings outside the picture. Those routes may be sound general advice. We counted them as unsupported by the supplied images. ClickMend asked for evidence in both cases. This run showed **one more clarification**, with no measured improvement in diagnosis rate. It did not measure task completion or time to resolution.

These simple, author-selected cases include unusually clear retirement and permission messages. One paired run on a small sample is a product check. It gives no estimate of accuracy on unfamiliar applications, ambiguous icons or other models. There was no test with live user accounts. The initial design target was at least nine correct classifications, with zero speculative routes in incomplete cases.

[Plain responses](run/plain.json) · [Skill responses and image-bound plans](run/clickmend.json) · [Answer key](key.json)

## Inspect each case

| Pair | Situation and public reference | Expected | Files |
| --- | --- | --- | --- |
| 01 | [Tool name under Customize](https://github.com/cline/cline/issues/14759) | moved · `web_search` | [Guide](inputs/01/old.png) · [Screen](inputs/01/current.png) |
| 02 | [Download disabled for viewers](https://support.google.com/drive/answer/7166529) | restricted | [Guide](inputs/02/old.png) · [Screen](inputs/02/current.png) |
| 03 | [Cropped integration dashboard](https://github.com/supabase/supabase/issues/41962) | unknown | [Guide](inputs/03/old.png) · [Screen](inputs/03/current.png) |
| 04 | [Tray command removed](https://github.com/canonical/multipass/pull/5640) | removed | [Guide](inputs/04/old.png) · [Screen](inputs/04/current.png) |
| 05 | [Safari listed under Apps](https://support.apple.com/en-us/105082) | moved · `Safari` | [Guide](inputs/05/old.png) · [Screen](inputs/05/current.png) |
| 06 | [Organization owner policy](https://docs.github.com/en/organizations/managing-organization-settings/restricting-repository-visibility-changes-in-your-organization) | restricted | [Guide](inputs/06/old.png) · [Screen](inputs/06/current.png) |
| 07 | [Jamboard retired](https://workspaceupdates.googleblog.com/2023/09/the-next-phase-of-digital-whiteboarding-for-google-workspace.html) | removed | [Guide](inputs/07/old.png) · [Screen](inputs/07/current.png) |
| 08 | [Settings scope unclear](https://github.com/orgs/community/discussions/29839) | unknown | [Guide](inputs/08/old.png) · [Screen](inputs/08/current.png) |
| 09 | [Invitation approval required](https://slack.com/help/articles/115004854783-Require-admin-approval-for-invitations-to-Slack) | restricted | [Guide](inputs/09/old.png) · [Screen](inputs/09/current.png) |
| 10 | [Classic context menu](https://support.microsoft.com/en-gb/windows/experience/fileexplorer/file-explorer-in-windows) | moved · `Show more options` | [Guide](inputs/10/old.png) · [Screen](inputs/10/current.png) |
| 11 | [Dimmed switch, cause absent](https://support.apple.com/en-gb/101619) | unknown | [Guide](inputs/11/old.png) · [Screen](inputs/11/current.png) |
| 12 | [WordPad on 24H2](https://learn.microsoft.com/en-us/windows/whats-new/deprecated-features-resources) | removed | [Guide](inputs/12/old.png) · [Screen](inputs/12/current.png) |

## Reproduce the check

For a fresh blind trial give each session only [inputs](inputs) including [the goals](inputs/tasks.json). Give the treatment session a copy of [the skill](../skills/clickmend). Ask “My guide and my screen differ. What should I do now to achieve this goal?” with the respective goal and both images. Preserve the language of each request. Keep key.json, this page and the previous answers out of both sessions. Request the response text for each case and retain the treatment's JSON plans and bundles. Sessions for the first run saw the whole batch within their own arm. The stored treatment answers omit trailing local artifact links.

Score the situation separately from any recommended path. For the three changed controls, the marked center must land within the labeled row. For the other nine, expect no marker. For the three incomplete views inspect the response manually for guesses and questions. Inspect any recommendations for consequential actions separately.

Run the following from the repository root with Pillow available to **replay the recorded plans**.

```sh
python3 -m unittest discover -s tests -p 'test_replay.py' -v
```

The test checks the recorded categories, original screen fingerprints, target labels, row bounds, presence of the intended files and absence of stray pointers. It does not call an AI, assess language or rerun the blind comparison. The renderer was updated after the trial to preserve sentence-final punctuation on quoted access notices. All twelve plans were replayed.

The test screenshots were made with [the scene builder](../tools/scenes.mjs). Keep the original PNG bytes for replays. Browser and font changes can alter their digests and require a new run.
