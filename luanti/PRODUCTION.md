# Record a build with Juniper

Use the creator’s Luanti project on `ysr-hameed/minecraft-build-studio`, branch `main`. This is the route for a request to make a video. For changes to the generator itself, leave the recording request alone unless the creator asks for a production run.

For each new video, submit a fresh request with a unique take ID. A new topic needs an original layout. Use an earlier design only when the creator asks to film it again. Check the plan locally, fix every reported issue and check again before pushing. Match the successful run to this request's commit, run ID, plan and take. Check both movies against Recording.json. Never offer an earlier video, saved file or the last successful run when the new one fails. Report the actual failure. Read Review.txt before delivery. Return the current Short, Tutorial, Studio ZIP, Publishing.txt, Review.txt and Tutorial.srt with the run link. Keep the public credits in each caption. Use only reviewed music and skins. Include the run number in the download names. Publishing.txt must include distinct copy for YouTube Shorts, Instagram Reels and the YouTube tutorial, with times from the final edits. Do not post anything to social media.

## Before offering topics

1. Check the current main branch and your actual permissions. Confirm that you can read the repo, submit the approved plan with a new request, follow GitHub Actions and download artifacts. Check which of the two access methods below is available. A failed shell clone alone says nothing about the connected GitHub app.
2. Read the design brief and check the requested mechanics against the plan format, `Build.schema.json`, `planner.py` and `film/init.lua`. The game supports more actions than the recorder. Never promise arbitrary gameplay. The recorder supports validated block placement, creative flight, rectangular digging, water pours and camera shots. For underground work use real excavation. For a new subject author a measured plan using those features.
3. If access or a required game action is unavailable, state exactly what cannot run and what is missing. Stop at that point. Do not switch tools to create a different video, substitute a catalogue build, approximate digging with a hill, or ask the creator to run a patch. When the creator asks for a generator change, implement and test it separately.

## Submit one approved project

Confirm the creator has authorized public production. Keep private material out of requests, plans and logs. Use a new name for a changed design. Review the geometry, stairs, headroom, rooms, guide text and both camera layouts.

**In an authenticated checkout**, run the following from `luanti` with the approved file. Use Python 3, Node, Git and the GitHub CLI with access to this repo.

```sh
python3 produce.py --check plans/my-build.json
python3 produce.py --submit plans/my-build.json --style woodland --skin ember
```

The check lists independent errors together when possible. Fix the reported coordinates in the source plan. Keep valid material IDs, respect the phase order and reserve openings in the earlier step. Rerun until the full route passes. Do not disable physics checks. If the engine cannot realize the request, explain the missing capability.

The second command checks the occupied cells against saved designs, including recolored and rotated copies. Use `--retake` only for an approved new recording of the same layout. Use `--resume` only for the exact unfinished submission. The second command checks the plan, fetches main, rechecks in a temporary checkout, commits only the plan and request, and pushes without force. It watches the Juniper push run for that commit and downloads the Studio archive. It checks the two timelines and step counts and writes both MP4s and the ZIP to `Movies/<run-id>/`. If monitoring was interrupted, use `python3 produce.py --resume <full-commit-sha>`. Check whether the commit landed before retrying any push.

**With the GitHub app**, follow the same workflow when the checkout or shell credentials are unavailable.

1. Read main and its exact commit SHA, verify push access and read the workflow. Validate the new plan with the repository checks. Use the project source from this SHA for local checks.
2. Create one tree based on main with only the approved `luanti/plans/<name>.json` and `luanti/request.txt`. Set line one to `plan:<name>`, line two to a unique take ID, then `style=woodland` and `skin=ember` unless the creator selected other options. Create a child commit and update main with the expected old SHA, without force. Stop on a conflict. A plan file on its own does not start recording.
3. Find the workflow run using that exact commit and event `push`. Follow `juniper.yml` through planning, both layouts, editing and packaging. Inspect failed job logs. Fix the actual cause within the approved scope. Never quietly change the subject, engine, duration or format to get a green run.
4. Fetch `Studio-<run-id>` for that run. Check both DONE markers, every action number, step counts, video decodes and the guide. The artifact expires after three days.

## Verify the downloaded files

For a GitHub app download, use an empty directory for this take. Use the expected values from the original submission and the Actions run. Taking them from an unverified ZIP would allow an older run to pass.

```sh
python3 produce.py --verify "$ARCHIVE" --run-id "$RUN_ID" --sha "$COMMIT" --idea "$REQUEST_LINE_ONE" --take "$REQUEST_LINE_TWO"
```

The downloader runs this check automatically when using submit or resume. A failed run, expired artifact, wrong take or missing publishing copy is an incomplete delivery. Keep all earlier exports separate. Review the suggested titles, captions, keywords, thumbnail text and chapters against the final footage. Keep unknown upload links as placeholders.

## Delivery

Inspect both cuts, especially excavation, high work, room views, corners and the final reveal. Return the actual Short, Tutorial, Publishing.txt, Tutorial.srt, Review.txt and Studio ZIP and identify scripted Luanti gameplay. A plan, mockup, preview, one layout or a workflow link alone is incomplete. If blocked, report the failed step, the run link if one exists, and what remains. Never claim a recording started until the matching run is visible.

## Publishing checks

Each new design should teach a specific technique. Write short, accurate step instructions that explain why the detail works. Keep the title, description and thumbnail faithful to the Luanti build. Check how this episode differs from earlier uploads. A changed color or title alone does little to help the viewer.

- The plan check compares solid cells against saved JSON plans. It ignores paint, water, excavation, position, rotation and reflection. Matching shapes stop production. At least 90% overlap appears in the review as a suggestion to check the design. This percentage is a studio setting, independent of platform policy.
- For a named plan, Actions also checks earlier requests in Git for that same name. A previous submission can include a failed attempt. Retry a failed job on its original commit when possible. For an authorized new take use `--retake`, the manual retake input, or `retake=yes` on its own line after the take ID. The full video must still be recorded again. Local download verification compares decoded frame signatures against saved `Movies/*/Recording.json` files. This catches identical sequences at the sampled size, not every possible re-edit or upload.
- Review the captions and chapter times in `Publishing.txt`. Keep the actual game name, source links, author credits, changes and license notices. The ZIP includes individual mod notices under `Guide/Licenses`. Read `Review.txt` and check the final platform disclosure settings, rights and originality before posting. No automated check can grant monetization or clear third-party rights.

### Audio and outfits

The default mix uses game sounds. `Tutorial.srt` contains timed build tips for the landscape edit. Upload it as an optional subtitle track after review. For a synthetic English guide, choose `slt` in Actions, add `voice=slt` to a new request or use `--voice slt`. The default is `off`. The offline voice uses FFmpeg with CMU Flite. It skips lines that cannot fit the step. The tips can therefore include text that was not spoken. The Short stays free of narration.

The `music` setting accepts `auto`, `off` or `approved` in Actions, in the request file or with `--music`. Daily auto mode composes a new instrumental score from synthesized sounds in score.py. For custom requests, auto selects from the reviewed list by run ID. An empty list gives game sounds without music. Approved mode requires a track. One available track will repeat. The previous Juniper cue stays available in the repo but is excluded until reviewed.

Use `rights.json` only for assets the creator has reviewed for commercial use, adaptation, public source distribution and the intended platforms. Keep actual contracts and private evidence out of the public repo. For each track under `audio/`, add a tracks entry with these fields.

| Field | Value |
| --- | --- |
| file | Ogg filename with letters, numbers, underscores or dashes and a duration over four seconds |
| sha256 | Exact file digest, available from `sha256sum audio/name.ogg` |
| credit | Public creator credit, source and license wording |
| evidence | A public license URL or non-sensitive internal record reference |
| commercial, redistribution | Both true only after verifying those permissions |
| ai | True for generated music, false otherwise |

For a custom builder, set `skin` to an object with the same evidence, credit, digest and permission fields for `skins/custom.png`. Omit file and ai for a skin. A missing declaration or changed file stops the run. These checks confirm the declaration and file match. The creator remains responsible for the permissions.
