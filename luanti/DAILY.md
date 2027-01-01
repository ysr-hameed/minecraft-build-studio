# Daily builds

[Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) targets a 07:15 start on main. All times here are India time. Uploads follow recording and validation. GitHub can delay or drop scheduled events.

- The independent 07:18 ChatGPT task checks whether a start was missed. Its only permitted edit is today's ISO date in `luanti/publish-date.txt` on main with the exact commit message `Publish BlockSaaz daily YYYY-MM-DD`. It depends on a connected GitHub account. Pause that task separately to stop its date commits.
- At 07:37 GitHub recovery can request an unreserved episode. The 08:47 recording timer remains enabled. All release paths share the planning lock, live date reservation and per-destination upload claims. When one reserves the day, the others skip.
- For a preview, select **Run workflow** on main, set **build** to **daily** and leave **publish_date** blank. For an intentional same-day release, set both **build** to **daily** and **publish_date** to today's India date in YYYY-MM-DD format. This requests a public upload when publishing is enabled. A stale date fails closed. Ordinary build pushes remain previews.
- A separate, explicitly requested extra episode requires a main push changing the date file to today's India date with the exact commit subject `Publish BlockSaaz daily YYYY-MM-DD extra`. The ordinary episode must already be published. Only one extra can be reserved, with its own build, upload claims and provider keys. Neither scheduled timers nor dispatches can request this slot. Both recordings count towards future duplicate checks.
- To pause all daily recording and release paths, set the [Actions variable](https://github.com/ysr-hameed/minecraft-build-studio/settings/variables/actions) `JUNIPER_DAILY` to `off`. Delete it to resume. GitHub may disable schedules after 60 days without repository activity. Check the Actions tab if runs stop.
- After the first Dragon Portal, the planner checks recent titles from ten public YouTube builder feeds, the weekly Minecraftbuilds community feed and Minecraft build coverage in Google News. Each signal is capped by source and weighted by age. Community mentions carry no YouTube view count. The planner ranks the matching subjects using aggregate scores. No posts or media are copied. If feeds fail or have no eligible themes, local rotation still works.
- The planner reads permanent `history.json` on main before choosing a topic. Every scheduled plan is saved before recording. Planned and unfinished episodes still count as used. It never resets history because a token, network request or file failed. The initial history includes the confirmed library episode from run 52225724565; it is not an audit of every past upload on the accounts.
- The Mineclonia recorder runs on both daily timers, dated recovery requests and files-only daily previews. It uses the approved Dragon Portal seed 14063622 for the first eligible launch. A previous portal reservation disables this launch choice. Custom requests keep their original Juniper recorder.
- The daily planner uses each of the original 18 lead subjects at most once. It can also build entirely new scenes from a structural base, a centrepiece, smaller forms and measured connections. It varies the cross sections, paths, spans, radial symmetry, branches, material palette and lighting. When ordinary pairings run out, a separate polar curve generator can grow a new sculptural crown with a visible number of petals.
- The planner scores public Minecraft build terms and pairs against the previous four weeks. It favours recent activity across independent feeds. This is a sample of builder activity. It cannot measure every trend or control recommendations.
- If the existing CoArena key is configured, a zero-price model can propose original 3D shapes for emerging objects and themes. The planner sends the date, approved public keywords and geometry instructions. It does not send raw titles, viewer details, previous plans or channel data. The compiler accepts only bounded solids and approved words. It rejects missing lighting, disconnected parts, unusable scale, unsafe input and bad camera plans. An unavailable service or invalid proposal falls back to local construction.
- A lead rests for 12 episodes and the local composer avoids reusing the same centrepiece with that lead for 180 episodes. These are rolling windows. History has no timed reset. The planner checks saved headlines, component combinations, the front, side and top outlines of the same subject, occupied cells across rotations and reflections (80% overlap), and lesson overlap (85%). It tries alternatives before stopping if none pass. New content requires no daily prompt or manual addition. The vocabulary, available shapes and recording space remain bounded. There is no guarantee of unlimited distinct designs.
- Both camera programs, the date, the seed, the exact placement list and the commit are bound to the same recording. Both cameras and the guide are checked before reservation. The recorders then validate real materials and confirm all placements. Portal scenes also require full ignition and two confirmed crossings. The package checks both exports, their decoded frames, the cover, source credits and all three captions before the upload jobs.
- Once history grows, older records move into checksum-addressed JSON pages under `luanti/history/`. The live index stays in `history.json`. Pages are written first, then linked with a conditional update. Missing or corrupt pages block publication. All pages and the active records participate in checks. Keep them together when copying the project.
- Before publishing, the package job matches the reservation to the build, video hashes, decoded-frame signatures and thumbnail. Both publisher steps read the current permanent record again. Missing history, an altered export or a duplicate blocks publication. GitHub writes use a file-version check with at most three conflict retries, preserving other records.
- The two cuts use the original local Juniper score and placement sound effects. The vertical edit is shared by YouTube and Instagram. Daily runs use these settings automatically. The style, outfit and narration choices in the manual form are for custom recordings.

## Following the landscape tutorial

The opening shows the completed build, a detail and the lighting change. The walkthrough starts within six seconds on a house. Each lesson briefly shows the instruction, then keeps just the current material, quantity and layer in the corner. The full quantities and chapter times are in the description. The shopping list, plot coordinates and pauseable maps follow the walkthrough. The first row faces the viewer. X increases to the right, Z towards the back and Y upwards.

Both layouts follow the same supported order. The lesson planner finishes one material before switching, holds glass until the frame is ready and rejects placements without an existing face. The recorder checks the actual neighbouring nodes before writing a block. Neither a camera cut nor a time budget can remove that check. The blueprint, Materials.csv and subtitles accompany the Studio download.

The live rotation ranks topics from the builder feeds and tests designed houses, towers, gates and courtyards before generated monuments. A failed or missing signal uses local options. A failed geometry, novelty, camera or support check disqualifies a candidate. There is no automatic guarantee of reach or an inexhaustible catalogue.

The public descriptions include the verified profile, contact address and two earlier tutorials. The public YouTube Short receives its own paired first comment through Zernio when comments are enabled. To make a link clickable on Shorts, set the related video in YouTube Studio. Pinning a comment is also a Studio action. Replies run every two hours and after a successful release. Only recognised questions on owned posts without replies are eligible. The scanner skips uncertain or ambiguous matches, makes no guesses about quantities and logs totals without viewer messages.

## Publishing and questions

Daily titles identify the build and address Minecraft builders. They use measured details when available. Each description and Reel caption gives a Minecraft palette suggestion based on the recorded blocks and identifies the build as unofficial. The keyword and hashtag describe this adaptation. Keep that context with the tags. The description identifies the footage as scripted Mineclonia on Luanti and links the pinned game source. See the [Minecraft naming guidelines](https://www.minecraft.net/en-us/usage-guidelines) and [YouTube metadata policy](https://support.google.com/youtube/answer/2801973).

The scheduled workflow publishes the public tutorial first. Its confirmed YouTube URL and exact title go at the top of both vertical captions. YouTube Shorts descriptions display plain text. If the public URL is missing, the workflow stops before either vertical upload. Private and unlisted links stay private. The saved Social.json contains the drafts before the public URL exists.

The separate [questions workflow](../.github/workflows/community.yml) checks up to 24 recent episode threads every two hours. It recognises common English and Hinglish questions on the tutorial, game, block counts and recording method. It uses the matching tutorial description for the count and URL. It skips replies, hidden comments, the owner and existing conversations. It sends up to eight answers per check, one per viewer per platform, with a stable request key per comment. It does not message users privately, like or delete anything, log comments, or send them to CoArena. Set `BLOCKSAAZ_REPLIES=off` to stop replies. Standalone checks on pushes and manual checks only read. The approved release can also reply after the videos are published.

## Get the videos

Download **Studio** from the run within three days. The daily package includes Short.mp4, Tutorial.mp4, Thumbnail.jpg, Blueprint.html, subtitles, credits, game notices, the signed plan and Social.json. Open Blueprint.html offline for layers and CSV export. The local planner and captions require no model key. Custom builds and standalone model checks remain separate.

Review the videos, facts, captions, disclosures and credits. For automatic uploads, [connect @blocksaaz with one Zernio key](BLOCKSAAZ.md#easy-setup-with-zernio) or use direct platform credentials. Scheduled runs publish to both @blocksaaz accounts using Zernio by default. Use the Actions variable `BLOCKSAAZ_PUBLISH=off` to keep filming without posting. Manual runs with a blank publish date stay on GitHub. No vidIQ connection is used.

## Check changes

Run these commands from luanti with Python 3 and Node 22. No game or model key is required for the checks.

```sh
python3 -m unittest test_daily
cd dragon
python3 -m unittest test_engine test_release test_generation test_sequence
python3 release.py check
```

Use NumPy for the engine tests. The check uses the next applicable India date, tests both camera programs and exercises the interactive guide. It never reserves a build or contacts an upload provider. A main push touching the recorder or its workflow with `[check-daily]` in the commit message requests one files-only daily rehearsal through the same workflow. Inspect both capture jobs and the Studio package. Release, channel claims and publication must remain skipped.

## Free tutorial thumbnails

The package saves the selected JPEG as a separate GitHub artifact for 14 days. After publication the cover job compares the public image to the exact verified JPEG. It waits for caching before trying a single Zernio thumbnail edit on the same public tutorial. Unavailable or ambiguous images cause no edit. This check is separate from video delivery. A permission error requires checking YouTube Studio's Intermediate features and the connected account. Avoid rerunning publishing jobs to fix artwork.

Every landscape tutorial automatically gets three 1280 × 720 full-screen covers. **Impact** uses a large two-line title, **Sweep** has a tighter title with more tilt, and **Wide** leaves more scenery around the build. Each uses an actual finished shot from the clean recording, before tutorial graphics. The generator adjusts colour, contrast and sharpness while keeping the recorded terrain, sky, lighting and build. The BlockSaaz mark stays on the comparison sheet.

For static shots the generator projects the placement ledger through the recorded camera. It keeps the whole measured build in the crop and fits outlined white and gold lettering to the open space on either side. A curved arrow points to a measured edge when there is room. Wide builds can use one line along the clearer edge to keep the letters readable on a phone. Moving shots or missing camera data keep the full frame without an arrow.

The Studio ZIP includes `Thumbnail-01.jpg`, `Thumbnail-02.jpg`, `Thumbnail-03.jpg`, their 320 × 180 mobile previews, `Thumbnail-options.jpg` and `Thumbnail.json`. Both recorder modes copy the winner exactly to `Thumbnail.jpg` for the existing daily publishing process. The report stores source times, crop coordinates, projected build bounds, title position, arrow tip, scores, hashes and the selected option.

Ranking considers clarity, daylight colour, build size, phone text size, arrow clearance and detail behind the headline. Scores measure visual properties and do not predict clicks. Only completed-build shots are eligible. Cards, diagrams and construction footage are excluded. Python, Pillow, the bundled Barlow Condensed and Space Grotesk fonts (OFL licenses under `luanti/fonts/`), and FFmpeg perform the work locally on the existing runner, with no paid image API or new key. Hosting/storage and publishing quotas still apply.

For an existing clean take:

```sh
python3 luanti/thumbnail.py TAKE/World/Movie.mp4 TAKE/Plan.json TAKE/World/edit.json OUTPUT
```

Use matching files from the same take. A final tutorial can contain title overlays even during a hero shot; exclude those ranges when making a demonstration from a final edit. Review the output at phone size. The image quality is still limited by the recorded architecture and lighting.

## Ongoing readiness and recovery

The recording schedules have no end date. This does **not** promise uninterrupted lifetime service or an unlimited supply of original architecture.

- **Daily recording readiness** checks the next applicable episode using the free local fallback and live history. It validates the design and both camera layouts without reserving a build, calling the model or uploading. Runs are at 06:35 India for today's episode and 19:53 India for tomorrow, and on relevant code pushes.
- **Check BlockSaaz accounts** checks the connected publishing identities at 06:41 India without sending media. Account checks also run when their workflow changes. A valid connection is not proof that the next platform upload will succeed.
- **Recover daily recordings** runs after a recording completes and at 07:37, 11:23, 15:23 and 19:23 India. Only its timers can start a missing episode. They check live history, active runs and upload claims before dispatching on main. It can retry failed jobs on the original SHA/run only on the same India date, up to three total attempts. It never recreates a reserved build or changes its topic. If any upload claim exists or publication may have started, it stops for reconciliation instead of risking duplicates. API POSTs are not blindly retried after a network timeout.
- A failed recovery request, exhausted attempts, uncertain upload or unavailable next design produces a failed check for investigation. GitHub notification settings determine email delivery. These checks cannot repair revoked credentials or a platform outage.
- Readiness reports the next validated local design and placement count. A camera failure causes another layout to be tried before the date is reserved.

## Privacy, disclosures and retries

The final job moves the current run from `ready` to `published` after all configured publishing jobs succeed. A missing status update alone never authorizes a resend. The public ledger stores our build geometry, normalized lesson text, date, run ID, topic, state and file signatures. Do not put viewer names, comments, emails, tokens, signed upload URLs or private briefs in it. Secrets stay in GitHub Actions secrets; upload addresses and response bodies are not printed. Existing narrow public-comment replies remain unchanged.

Keep the scripted Luanti label, source credits, actual game identity and required media disclosures. Minecraft references describe the documented adaptation for Minecraft builders. Titles and thumbnails must represent the real video. These controls cannot guarantee platform approval, monetization, privacy-law compliance or immunity from copyright claims. Platform rules and provider terms can change.

For a capture or edit failure, retry the failed jobs on the original run. Do not create another daily run to evade a reservation. Successful plan/package jobs retain their records and artifacts. The three destination upload claims are made before sending media; an uncertain publication stops for account reconciliation instead of guessing and posting twice. If artifacts expire or all retries fail, the reserved topic remains used and the next date tries a different one. Never delete history to force an upload.

References: [YouTube originality policy](https://support.google.com/youtube/answer/1311392), [YouTube thumbnails](https://support.google.com/youtube/answer/72431), [Zernio YouTube publishing](https://docs.zernio.com/platforms/youtube), [Zernio media uploads](https://docs.zernio.com/guides/media-uploads).
