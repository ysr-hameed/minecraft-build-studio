# Daily builds

GitHub runs [Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) on public main at 07:15 India time (01:45 UTC). GitHub can start late. No laptop, ChatGPT session or game login is needed.

- Open the workflow and select **Run workflow** on main with **build** set to **daily** to film today's design manually. This also works while the schedule is paused. Running twice on the same date can repeat a build.
- To pause the timer, set the [Actions variable](https://github.com/ysr-hameed/minecraft-build-studio/settings/variables/actions) `JUNIPER_DAILY` to `off`. Delete it to resume. GitHub may disable schedules after 60 days without repository activity. Check the Actions tab if runs stop.
- The scheduled planner reads the public upload feeds of ten Minecraft builders. It checks titles from the last 42 days against twelve themes, weighs views per day and recent uploads, and caps each channel’s influence. This is a sample of builder activity. It does not measure global search volume. Only aggregate theme scores enter the model prompt. It never downloads other creators’ recordings, music or plans.
- The planner skips up to five recent themes using the most recent 100 GitHub artifacts. It cycles through 120 sets of dimensions and alternates the staircase and wing between sides. The buildings share a two-storey core. Each combines its own roof, wing, furniture and exterior details. Themes and layouts can eventually recur. A date rotation and local captions are available if the feeds or model fail.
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
