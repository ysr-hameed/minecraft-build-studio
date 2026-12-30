# Daily builds

[Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) targets a 07:15 start on main. All times here are India time. Uploads follow recording and validation. GitHub can delay or drop scheduled events.

- The independent 07:18 ChatGPT task checks whether a start was missed. Its only permitted edit is today's ISO date in `luanti/publish-date.txt` on main with the exact commit message `Publish BlockSaaz daily YYYY-MM-DD`. It depends on a connected GitHub account. Pause that task separately to stop its date commits.
- At 07:37 GitHub recovery can request an unreserved episode. The 08:47 recording timer remains enabled. All release paths share the planning lock, live date reservation and per-destination upload claims. When one reserves the day, the others skip.
- For a preview, select **Run workflow** on main, set **build** to **daily** and leave **publish_date** blank. For an intentional same-day release, set both **build** to **daily** and **publish_date** to today's India date in YYYY-MM-DD format. This requests a public upload when publishing is enabled. A stale date fails closed. Ordinary build pushes remain previews.
- To pause all daily recording and release paths, set the [Actions variable](https://github.com/ysr-hameed/minecraft-build-studio/settings/variables/actions) `JUNIPER_DAILY` to `off`. Delete it to resume. GitHub may disable schedules after 60 days without repository activity. Check the Actions tab if runs stop.
- The planner checks recent titles from ten public YouTube builder feeds, the weekly Minecraftbuilds community feed and Minecraft build coverage in Google News. Each signal is capped by source and weighted by age. Community mentions carry no YouTube view count. The planner stores aggregate scores and feed counts. No posts or media are copied. If feeds fail or have no eligible themes, local rotation still works.
- The planner reads permanent `history.json` on main before choosing a topic. Every scheduled plan is saved before recording. Planned and unfinished episodes still count as used. It never resets history because a token, network request or file failed. The initial history includes the confirmed library episode from run 52225724565; it is not an audit of every past upload on the accounts.
- The daily picker draws from 18 non-house subjects in six groups. It combines four to six builds with a shared route, varying their scale, placement and profiles. The eight new designs include a dragon, kraken, balloon, submarine, portal, sword, volcano and butterfly. The original estates are still available for custom builds. The daily picker excludes them, lodges and treehouses, even when house trends dominate.
- Each lead rests for at least 12 episodes. The previous two lead groups are excluded when alternatives exist. The planner prioritizes less-used subjects and ranks eligible themes by recent signals. It never reuses a saved combination. The two featured subjects cannot appear together in a headline again for 90 episodes, including in reverse order. It prefers limited overlap with the last three sites and rejects at least 80% geometry overlap or 85% lesson overlap with any archived entry. These checks are on a finite, expandable catalogue.
- The planner searches alternative sites before recording, with up to twelve full compilation attempts. Each candidate must contain 800–2,200 actions and 30–64 lessons. It checks structure, entrances, flagged destinations, details and both camera layouts. If all attempts fail the date remains unreserved and no stale plan is uploaded. This extends the run beyond the original estate list. A finite set of building techniques cannot guarantee unlimited original work or a successful upload every day.
- Once history grows, older records move into checksum-addressed JSON pages under `luanti/history/`. The live index stays in `history.json`. Pages are written first, then linked with a conditional update. Missing or corrupt pages block publication. All pages and the active records participate in checks. Keep them together when copying the project.
- Before publishing, the package job matches the reservation to the build, video hashes, decoded-frame signatures and thumbnail. Both publisher steps read the current permanent record again. Missing history, an altered export or a duplicate blocks publication. GitHub writes use a file-version check with at most three conflict retries, preserving other records.
- Original estates check access to the hall, side room, stair landing, upstairs gallery and balcony. It also checks light positions, structural posts, door clearance, block placement and both camera layouts. The tutorial retains all steps and material cards. The Short uses selected shots. A failed design triggers another planning attempt before recording.
- Daily auto music uses the local Juniper synthesizer. The date and plan determine the notes, tempo, percussion and sound. The tutorial and Short get different arrangements. The vertical edit is shared by YouTube and Instagram. No third-party songs, samples, subscriptions or extra keys are needed. The generator cannot promise immunity from mistaken copyright claims.

## Publishing and questions

For builds with at least two suitable material swaps, the titles name Luanti and end with “For Minecraft Builders”. Each description and Reel caption gives a Minecraft palette suggestion based on the recorded blocks and identifies the build as unofficial. The keyword and hashtag describe this adaptation. Keep that context with the tags. The video itself shows Luanti. See the [Minecraft naming guidelines](https://www.minecraft.net/en-us/usage-guidelines) and [YouTube metadata policy](https://support.google.com/youtube/answer/2801973).

The scheduled workflow publishes the public tutorial first. Its confirmed YouTube URL and exact title go at the top of both vertical captions. YouTube Shorts descriptions display plain text. If the public URL is missing, the workflow stops before either vertical upload. Private and unlisted links stay private. The saved Social.json contains the drafts before the public URL exists.

The separate [questions workflow](../.github/workflows/community.yml) checks up to 15 recent episode threads every six hours. It only answers simple English requests about the full tutorial, game name or total placements. It uses the matching tutorial description for the count and URL. It skips replies, hidden comments, the owner and existing conversations. It sends up to eight answers per check, one per viewer per platform, with a stable request key per comment. It does not message users privately, like or delete anything, log comments, or send them to CoArena. Set `BLOCKSAAZ_REPLIES=off` to stop replies. Pushes and manual checks only read.

## Optional model

Create a personal [CoArena API key](https://coarena.ai/account/api) with inference access only. Save it as a [GitHub Actions secret](https://github.com/ysr-hameed/minecraft-build-studio/settings/secrets/actions/new) named `COARENA_API_KEY`. Never send the key in chat. CoArena can store prompts and replies. Scheduled builds, manual daily runs and the connection test send public design choices and tutorial steps to CoArena. Review changes to main before running code with a secret.

To check the secret, run [Check CoArena for BlockSaaz](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/coarena.yml) on main. This test also runs when its own workflow file changes. It checks real design and caption requests with sample timings. It never posts or records videos. A failed test leaves the local fallback available.

The default is `gpt-6-2-sol`. To change it, set the Actions variable `COARENA_MODEL` to an ID from MODELS in daily.py. The backup is `deepseek-v4-1-flash-1017`. The workflow checks for zero input and output prices in the public model list. Free usage limits apply. If the key is missing, prices cannot be checked, a limit is reached or the replies fail validation, local rules take over. The model chooses the topic, wall, roof and yard. Python computes the blocks and checks them before filming.

## Get the videos

Open the run on GitHub and download **Studio** within three days. It contains Short.mp4, Tutorial.mp4, the guides, subtitles, credits and Publishing.txt. Daily runs also add Social.json with YouTube Short, YouTube tutorial and Instagram Reel drafts. Plan.json records the model used for design under daily.source. Social.json records the writer under source. A value of local means the built-in rules ran.

Review the videos, facts, captions, disclosures and credits. For automatic uploads, [connect @blocksaaz with one Zernio key](BLOCKSAAZ.md#easy-setup-with-zernio) or use direct platform credentials. Scheduled runs publish to both @blocksaaz accounts using Zernio by default. Use the Actions variable `BLOCKSAAZ_PUBLISH=off` to keep filming without posting. Manual runs with a blank publish date stay on GitHub. No vidIQ connection is used.

## Check changes

Run these commands from luanti with Python 3 and Node 22. No game or model key is required for the checks.

```sh
python3 -m unittest test_daily
python3 daily.py
python3 review_plan.py --blueprint Blueprint.json
```

The **BlockSaaz daily research and checks** workflow tries live research, captions and audio without posting. The **Check daily builds** action tests the planner and both camera layouts without a secret or a recording. If a production job fails, open the first failed step. Fix invalid blocks or blocked paths in the design. For a temporary runner failure, use GitHub's retry for failed jobs. Keep the recording ID with both files.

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
- Readiness reports eligible subjects and the next validated local design. A camera failure causes another layout to be tried before the date is reserved.

For Shorts, a camera that hides the active block or builder is no longer accepted as a fallback. Rear/side/interior views are tried, then another clear passage of the same chapter can be selected. If a selected chapter has no clear passage, planning fails before recording. The tutorial and complete placement ledger are preserved.

## Privacy, disclosures and retries

The final job moves the current run from `ready` to `published` after all configured publishing jobs succeed. A missing status update alone never authorizes a resend. The public ledger stores our build geometry, normalized lesson text, date, run ID, topic, state and file signatures. Do not put viewer names, comments, emails, tokens, signed upload URLs or private briefs in it. CoArena receives public design/caption inputs, not account secrets or viewer conversations. Secrets stay in GitHub Actions secrets; upload addresses and response bodies are not printed. Existing narrow public-comment replies remain unchanged.

Keep the scripted Luanti label, source credits, actual game identity and required media disclosures. Minecraft references describe the documented adaptation for Minecraft builders. Titles and thumbnails must represent the real video. These controls cannot guarantee platform approval, monetization, privacy-law compliance or immunity from copyright claims. Platform rules and provider terms can change.

For a capture or edit failure, retry the failed jobs on the original run. Do not create another daily run to evade a reservation. Successful plan/package jobs retain their records and artifacts. The three destination upload claims are made before sending media; an uncertain publication stops for account reconciliation instead of guessing and posting twice. If artifacts expire or all retries fail, the reserved topic remains used and the next date tries a different one. Never delete history to force an upload.

References: [YouTube originality policy](https://support.google.com/youtube/answer/1311392), [YouTube thumbnails](https://support.google.com/youtube/answer/72431), [Zernio YouTube publishing](https://docs.zernio.com/platforms/youtube), [Zernio media uploads](https://docs.zernio.com/guides/media-uploads).
