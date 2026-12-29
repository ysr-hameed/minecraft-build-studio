# Daily builds

GitHub runs [Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) on public main at 07:15 India time (01:45 UTC). A second timer at 08:47 India time (03:17 UTC) covers a missed start. GitHub can delay or drop either event. No laptop, ChatGPT session or game login is needed.

- Both timers use the same planner and publishing rules. If the timers arrive together, only one scheduled plan runs at a time. The first one to reserve the date owns it. A later plan skips even if the first recording failed. Inspect the original run before retrying any unfinished jobs. If neither event arrives, there is no automatic recovery that day.
- Open the workflow and select **Run workflow** on main with **build** set to **daily** to film today's design manually. This also works while the schedule is paused. Manual runs do not reserve or publish an episode. Scheduled runs reserve at most one build per date.
- To pause both timers, set the [Actions variable](https://github.com/ysr-hameed/minecraft-build-studio/settings/variables/actions) `JUNIPER_DAILY` to `off`. Delete it to resume. GitHub may disable schedules after 60 days without repository activity. Check the Actions tab if runs stop.
- The scheduled planner reads the public upload feeds of ten Minecraft builders. It checks titles from the last 42 days against twelve themes, weighs views per day and recent uploads, and caps each channel’s influence. This is a sample of builder activity. It does not measure global search volume. Only aggregate theme scores enter the model prompt. It never downloads other creators’ recordings, music or plans.
- The planner reads permanent `history.json` on main before choosing a topic. Every scheduled plan is saved before recording. Planned and unfinished episodes still count as used. It never resets history because a token, network request or file failed. The initial history includes the confirmed library episode from run 52225724565; it is not an audit of every past upload on the accounts.
- A used building family is excluded permanently. The planner also rejects at least 80% overlap in solid construction, ignoring paint, horizontal rotation, reflection and position. Planting and water do not count toward freshness. At least 85% repeated normalized lesson text also stops a candidate. These are studio checks, not platform rules or semantic guarantees. A new name or palette does not qualify as a new episode.
- Candidates that fail validation are discarded and other unused families are tried, at most once each. If none passes, the workflow succeeds with a clear skipped-day summary and no capture or publication. The present generator has twelve families with a shared two-storey core. It cannot supply unlimited original architecture. New genuinely distinct families must be added and reviewed as the catalogue runs out; never lower the checks merely to keep posting.
- Before publishing, the package job matches the reservation to the build, video hashes, decoded-frame signatures and thumbnail. Both publisher steps read the current permanent record again. Missing history, an altered export or a duplicate blocks publication. GitHub writes use a file-version check with at most three conflict retries, preserving other records.
- Each design checks access to the hall, side room, stair landing, upstairs gallery and balcony. It also checks light positions, structural posts, door clearance, block placement and both camera layouts. The tutorial retains all steps and material cards. The Short uses selected shots. A failed design triggers another planning attempt before recording.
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

Review the videos, facts, captions, disclosures and credits. For automatic uploads, [connect @blocksaaz with one Zernio key](BLOCKSAAZ.md#easy-setup-with-zernio) or use direct platform credentials. Scheduled runs publish to both @blocksaaz accounts using Zernio by default. Use the Actions variable `BLOCKSAAZ_PUBLISH=off` to keep filming without posting. Manual runs stay local to GitHub. No vidIQ connection is used.

## Check changes

Run these commands from luanti with Python 3 and Node 22. No game or model key is required for the checks.

```sh
python3 -m unittest test_daily
python3 daily.py
python3 review_plan.py --blueprint Blueprint.json
```

The **BlockSaaz daily research and checks** workflow tries live research, captions and audio without posting. The **Check daily builds** action tests the planner and both camera layouts without a secret or a recording. If a production job fails, open the first failed step. Fix invalid blocks or blocked paths in the design. For a temporary runner failure, use GitHub's retry for failed jobs. Keep the recording ID with both files.

## Free tutorial thumbnails

`thumbnail.py` now creates three distinct 1280 × 720 JPEG covers for **every landscape tutorial**, including custom/manual runs, during `finish.py`. It samples only completed-building views (`Preview`, `Courtyard`, `Lanterns`) and rejects blank, very dark and heavily clipped frames. Construction shots, inventory cards and blueprint overlays are excluded. The clean movie supplies the source; the entire camera frame is retained, with restrained colour and sharpening. There is no invented building, fake before/after, stock image or image API.

- `Thumbnail-01.jpg`: large skyline headline with a soft gradient.
- `Thumbnail-02.jpg`: stacked editorial headline on the less detailed side.
- `Thumbnail-03.jpg`: minimal lower headline with a subtle gradient.
- `Thumbnail.jpg`: exact copy of the automatically selected option; existing YouTube and Zernio uploads keep using this filename.
- `Thumbnail-01-mobile.jpg` through `Thumbnail-03-mobile.jpg`: 320 × 180 phone-size previews.
- `Thumbnail-options.jpg`: comparison sheet showing all three and the selected option.
- `Thumbnail.json`: source timestamps, scores, layout measurements, winner, run ID and hashes.

Selection rewards frame clarity and readable type, and penalizes detail underneath the headline. It prefers different camera views when their visual scores are close. If only one usable view exists, the three typography treatments remain distinct. Selection is deterministic and works offline. **The score is not predicted CTR, semantic building detection or a YouTube A/B test.** It cannot recognize every obstructed roof or judge architectural appeal. Review the comparison sheet on a phone; the image quality remains limited by the captured building, framing and lighting. A title uses up to four whole words from the real project name (or a matching daily category), never invented clickbait.

Both single-recorder and parallel-recorder artifacts include the full set; the Studio package carries it forward automatically. The scheduled tutorial sends the selected JPEG through Zernio or the direct YouTube thumbnail endpoint. Shorts and Reels retain their current covers. Custom-thumbnail eligibility and provider support still apply; a video receipt alone does not prove the platform applied its cover. No existing published video is changed by regenerating examples locally.

Python, Pillow, DejaVu fonts and FFmpeg do all thumbnail work on the existing runner, with no API key, image-generation fee or model subscription. CPU work and artifact storage still use the host's quota; publishing-service charges are separate. A complete set is staged before replacing outputs, and a generation failure stops the finish job.

To regenerate covers from an existing take (without recording or uploading):

```sh
python3 luanti/thumbnail.py TAKE/World/Movie.mp4 TAKE/Plan.json TAKE/World/edit.json OUTPUT
```

Use matching movie, plan and edit files from the same take. Use the clean `World/Movie.mp4` before teaching overlays. Finished tutorials can also have title graphics on hero shots; do not pass those as clean input without first excluding the affected ranges. Test with `cd luanti && python3 -m unittest test_thumbnail`.

## Privacy, disclosures and retries

The public ledger stores our build geometry, normalized lesson text, date, run ID, topic, state and file signatures. Do not put viewer names, comments, emails, tokens, signed upload URLs or private briefs in it. CoArena receives public design/caption inputs, not account secrets or viewer conversations. Secrets stay in GitHub Actions secrets; upload addresses and response bodies are not printed. Existing narrow public-comment replies remain unchanged.

Keep the scripted Luanti label, source credits, actual game identity and required media disclosures. Minecraft references describe the documented adaptation for Minecraft builders. Titles and thumbnails must represent the real video. These controls cannot guarantee platform approval, monetization, privacy-law compliance or immunity from copyright claims. Platform rules and provider terms can change.

For a capture or edit failure, retry the failed jobs on the original run. Do not create another daily run to evade a reservation. Successful plan/package jobs retain their records and artifacts. The three destination upload claims are made before sending media; an uncertain publication stops for account reconciliation instead of guessing and posting twice. If artifacts expire or all retries fail, the reserved topic remains used and the next date tries a different one. Never delete history to force an upload.

References: [YouTube originality policy](https://support.google.com/youtube/answer/1311392), [YouTube thumbnails](https://support.google.com/youtube/answer/72431), [Zernio YouTube publishing](https://docs.zernio.com/platforms/youtube), [Zernio media uploads](https://docs.zernio.com/guides/media-uploads).
