# Record a build with Juniper

Use the creator’s Luanti project on `ysr-hameed/minecraft-build-studio`, branch `main`. This is the route for a request to make a video. For changes to the generator itself, leave the recording request alone unless the creator asks for a production run.

## Before offering topics

1. Check the current main branch and your actual permissions. Confirm that you can read the repo, submit the approved plan with a new request, follow GitHub Actions and download artifacts. Check which of the two access methods below is available. A failed shell clone alone says nothing about the connected GitHub app.
2. Read the design brief and check the requested mechanics against the plan format, `Build.schema.json`, `planner.py` and `film/init.lua`. The game supports more actions than the recorder. Never promise arbitrary gameplay. The recorder supports validated block placement, temporary platforms, rectangular digging, water pours and camera shots. For underground work use real excavation. For a new subject author a measured plan using those features.
3. If access or a required game action is unavailable, state exactly what cannot run and what is missing. Stop at that point. Do not switch tools to create a different video, substitute a catalogue build, approximate digging with a hill, or ask the creator to run a patch. When the creator asks for a generator change, implement and test it separately.

## Submit one approved project

Confirm the creator has authorized public production. Keep private material out of requests, plans and logs. Use a new name for a changed design. Review the geometry, stairs, headroom, rooms, guide text and both camera layouts.

**In an authenticated checkout**, run the following from `luanti` with the approved file. Use Python 3, Node, Git and the GitHub CLI with access to this repo.

```sh
python3 produce.py --check plans/my-build.json
python3 produce.py --submit plans/my-build.json --style woodland --skin ember
```

The second command checks the plan, fetches main, rechecks in a temporary checkout, commits only the plan and request, and pushes without force. It watches the Juniper push run for that commit and downloads the Studio archive. It checks the two timelines and step counts and writes both MP4s and the ZIP to `Movies/<run-id>/`. If monitoring was interrupted, use `python3 produce.py --resume <full-commit-sha>`. Check whether the commit landed before retrying any push.

**With the GitHub app**, follow the same workflow when the checkout or shell credentials are unavailable.

1. Read main and its exact commit SHA, verify push access and read the workflow. Validate the new plan with the repository checks. Use the project source from this SHA for local checks.
2. Create one tree based on main with only the approved `luanti/plans/<name>.json` and `luanti/request.txt`. Set line one to `plan:<name>`, line two to a unique take ID, then `style=woodland` and `skin=ember` unless the creator selected other options. Create a child commit and update main with the expected old SHA, without force. Stop on a conflict. A plan file on its own does not start recording.
3. Find the workflow run using that exact commit and event `push`. Follow `juniper.yml` through planning, both layouts, editing and packaging. Inspect failed job logs. Fix the actual cause within the approved scope. Never quietly change the subject, engine, duration or format to get a green run.
4. Fetch `Studio-<run-id>` for that run. Check both DONE markers, every action number, step counts, video decodes and the guide. The artifact expires after three days.

## Delivery

Inspect both cuts, especially excavation, high work, room views, corners and the final reveal. Return the actual Short, Tutorial and Studio ZIP and identify scripted Luanti gameplay. A plan, mockup, preview, one layout or a workflow link alone is incomplete. If blocked, report the failed step, the run link if one exists, and what remains. Never claim a recording started until the matching run is visible.
