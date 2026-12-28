# Daily builds

GitHub runs [Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) on public main at 07:15 India time (01:45 UTC). GitHub can start late. No laptop, ChatGPT session or game login is needed.

- Open the workflow and select **Run workflow** on main with **build** set to **daily** to film today's design manually. This also works while the schedule is paused. Running twice on the same date can repeat a build.
- To pause the timer, set the [Actions variable](https://github.com/ysr-hameed/minecraft-build-studio/settings/variables/actions) `JUNIPER_DAILY` to `off`. Delete it to resume. GitHub may disable schedules after 60 days without repository activity. Check the Actions tab if runs stop.
- The daily series uses eight hall designs, six side features, two sizes and four path lengths. The 384 base combinations repeat. Each day the planner offers three projects from this set. The model compares the opening shot, the night view and a lesson from each design. It picks one, with a local choice if the network is unavailable. This is a creative choice without live search or trend data. Some share a floor plan. A commissioned building still needs its own measured plan. The schedule ignores request.txt.
- One plan drives both layouts. The game checks reach, line of sight and support. The planner checks the walk from the porch to both rooms and the side path. The builder can fly for high work. The tutorial shows the blocks and counts. Music stays off until a reviewed track is available.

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

The **Check daily builds** action tests the planner and both camera layouts without a secret or a recording. If a production job fails, open the first failed step. Fix invalid blocks or blocked paths in the design. For a temporary runner failure, use GitHub's retry for failed jobs. Keep the recording ID with both files.
