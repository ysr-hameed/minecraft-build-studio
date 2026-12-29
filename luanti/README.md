# Juniper for Luanti

[Connect @blocksaaz once for automatic YouTube and Instagram uploads](BLOCKSAAZ.md#easy-setup-with-zernio) from scheduled builds. Manual video requests stay in GitHub.

[Daily builds and social drafts](DAILY.md) run on main at 7:15 am India time. They use the same two recording layouts. A custom idea still gets a separate design and request.

Use this repository’s Juniper workflow for Luanti videos. Read [the production steps](PRODUCTION.md) before offering topics. Check GitHub write access, Actions access and artifact downloads first. When authorized, handle the push, run and download yourself. If the requested action or access is missing, say exactly what is blocked. Do not switch engines, imitate a missing feature, make a substitute render or hand the creator a patch and Termux commands unless requested.

For each new video, submit a fresh request with a unique take ID. A new topic needs an original layout. Use an earlier design only when the creator asks to film it again. Check the plan locally, fix every reported issue and check again before pushing. Match the successful run to this request's commit, run ID, plan and take. Check both movies against Recording.json. Never offer an earlier video, saved file or the last successful run when the new one fails. Report the actual failure. Read Review.txt before delivery. Return the current Short, Tutorial, Studio ZIP, Publishing.txt, Review.txt and Tutorial.srt with the run link. Keep the public credits in each caption. Use only reviewed music and skins. Include the run number in the download names. Publishing.txt must include distinct copy for YouTube Shorts, Instagram Reels and the YouTube tutorial, with times from the final edits. Do not post anything to social media.

Give the agent a building idea. It should design a complete project, run [Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) on main and return both videos. Review the [production brief](MASTER-PROMPT.md) first. The recorded game is Luanti running Minetest Game. The player follows a scripted route. No game account or paid inference key is required.

## What a finished project looks like

[Moonrise Inn](tsukimi.py) demonstrates a 20 × 18 plot, 39 lessons and 1,124 actions. Two furnished floors connect by a staircase. Gold tips lift the two roofs, and an eleven-lamp moon lights the front screen. A maple frames the approach beside a lantern pond. A snow-capped mountain rises behind the inn. Use the [editable plan](plans/moonrise.json) to study the sequence. For a new commission, change the layout, signature feature, circulation, rooms and landscape to match the brief.

| Output | What to check |
| --- | --- |
| Short.mp4 | Native 1080 × 1920 edit, early reveal, selected building passes and an unobstructed finish |
| Tutorial.mp4 | Separate 1280 × 720 capture, complete shopping list after the reveal, one instruction and material counts for each step |
| Guide/Handbook and Handbook.ffconcat | Illustrated inventory pages, measured grid drawings, step overlays and their exact frame timing. Guide.ass is a separate text-only fallback. |
| Guide/Step-materials.csv | Start time, exact Luanti material, node ID, quantity and unit per step |
| Guide/Materials.csv and Blocks.csv | Project ledger and exact locations. Several creative IDs can map to one Luanti node. The shopping list combines them. |
| Guide/Blueprints | Numbered levels with the front at row 1. Follow the letter key on each sheet. |
| Guide/Details.csv | Times, viewing direction, dimensions and action ranges for the drawings shown in the tutorial |
| Builder.png | The actual 64 × 32 Luanti skin shared by both recordings |
| Guide/Architecture.json | Design notes and verified regions when supplied by a custom steps plan |
| Thumbnail.jpg and Thumbnail-01/02/03.jpg | Automatically selected cover plus three alternatives, mobile previews, comparison sheet and source/score receipt; see [thumbnail details](DAILY.md#free-tutorial-thumbnails) |
| Studio ZIP | Both edits, guide, source cues, licenses and logs for checking the capture |

The tutorial shows the selected skin and isometric block icons from the capture. Each page holds up to twelve materials. Step counters use the same icons. The editor carries the pack in the landscape take so a parallel edit can reproduce it on a fresh machine. For older takes, regenerate the original Juniper style and skin with art.cjs before finishing. Run setup_runtime.py for the pinned Minetest Game textures. The portrait edit stays clean.

Both edits use 25 fps H.264 and stereo AAC. The editor mixes game sounds with a new instrumental score on daily builds. Custom requests use reviewed tracks. For optional English narration and music settings, see [the production guide](PRODUCTION.md#publishing-checks). Quantities are placed blocks. The water line counts pours from a reusable bucket. For example, a 6 × 4 pond can take nine pours and cover 24 cells.

## How the builder moves

Both edits use the same builder route. The builder walks on level ground and uses creative flight for high work. You can see the builder rise, hover to place a block and land on a clear surface. No temporary blocks appear under the builder. Separate work areas can still have a camera cut. Digging and pouring water require solid footing.

The planner checks the whole flight path for headroom and space. Before each click, the builder turns to the target, stops and swings. The game checks the distance and the exact face again. Glass blocks the builder’s reach. If there is no clear view, move the furniture step before the roof or leave a larger opening. Recompile older blueprints from the original plan before recording.

## Camera views

The camera stays on the same side of the work when possible. Several cuts can share a fixed view while the builder moves to a new position. The recorder checks the view against the walls already built and moves closer for indoor work. The tutorial shows digging from a corner and adjusts for depth every two layers.

For the Short, Juniper chooses the highlights before recording. A small nearest-neighbor model in portrait.py uses examples of building tasks to suggest a shot size and tilt from the footprint, height and builder movement. Long rows need space. A lamp, bed or desk gets a closer view. The planner tests nearby angles against walls, flight paths and headroom, including changes that happen between highlights. It looks for a sequence that keeps the work visible with few camera changes. A tight space can still require a wider view. If no clear camera exists for one passage, another passage of the same chapter is selected. A chapter with no unobstructed passage stops planning before recording; hidden work is never accepted as a fallback. The model runs locally with no API key.

The Short uses a native 1080 × 1920 game window and a separate higher quality H.264 encode. Keep dynamic shadows off for smoother movement on CPU recorders.

## From idea to video

For a custom walkable project use [the full design review](MASTER-PROMPT.md) and the compact [reviewed plan](plans/moonrise.json). Its optional `architecture` field adds real preflight tests. The older full schema and catalogue remain compatible without this field. The review checks positions on solid blocks in authored X, level, depth coordinates. Give the supporting block under the player for `entry` and each named destination. List open positions in `clear`. Define each detail by inclusive minimum and maximum coordinates and the expected counts for selected planner block IDs. Region counts cover the whole finished ledger, while tutorial counts cover only the current step. The program checks declared places and counts. It cannot judge the style or discover an undeclared room.

1. For a new custom idea write a fresh plan in `luanti/plans/<name>.json`. Use lowercase letters, digits, hyphens and underscores for the name. Start with the full [schema](Build.schema.json) or use the shorter [Moonrise steps format](plans/moonrise.json). A step contains a phase, a specific instruction and a list of boxes. Each box gives the block ID, X, Y, depth, width, height and length. Y starts at zero and positive depth points toward the front. Use air only to cut holes in the current step. An optional `topics` list supplies a plain heading of 1–32 characters for each step in order. The recorder adds the digging heading automatically.
2. From luanti run `python3 review_plan.py --plan plans/<name>.json`. Inspect the dimensions, support, unique placements, covered actions, hovering placements and design warnings. A warning prompts a design review. A small build explicitly requested by the creator can stay small. Check clear entrances, stairs, interiors, feature placement and final views separately. An automated count cannot establish visual quality.
3. Set the first line of `luanti/request.txt` to `plan:<name>`. Change the second line to a new take number for repeat runs. With write access and authorization, commit the plan and changed request together to main. A new plan file alone does not start recording. The manual workflow accepts the same input. Requests, code, logs and artifacts are public. Do not include private material.
4. Follow the run for that commit through planning, portrait, landscape and packaging. Slow local rendering is a reason to use the hosted workflow. Preserve both captures, approved audio, head movement, lesson graphics and construction stages. A remote run may take many minutes. Read the log before retrying failed jobs. Artifacts expire after three days.
5. Download the **Studio** artifact, inspect both videos and return the two MP4s and ZIP. Preserve the attribution files. If a job fails or a host lacks permission, describe the blocker, link the run when available and state what remains. Do not claim completion for a local preview or one video.

## Faster recording on main

The planner assigns one to six recorders per layout based on the camera list. Long builds split at existing cuts. Each runner creates a fresh world, replays the preceding placements and records one extra lead-in shot at joins. The editor discards that overlap and measures the usable frames between slates. Water and final views stay together. The same editor assembles all shots for a layout and mixes the soundtrack once. Frame rate, resolution, encoding presets, camera moves, tutorial cards and material counts stay the same.

The two layouts can occupy up to 12 concurrent runners during recording. More runners and temporary raw recordings trade extra compute and storage for a shorter wait. The film artifacts expire after a day. Studio expires after three days. Queue time varies. For a constrained account use the manual workflow's single-recorder option. Small projects already use one recorder per layout. Local build.py also defaults to a single recorder. Only a complete single-recorder run exports a local Play save.

Check the Studio artifact after the package job. In parallel mode each edit entry carries a zero-based part number. Its source times are relative to that part's raw recording. The combined timeline rebases each runner's clock. Each film artifact retains its own original timeline. Frame timing, clouds and animation can differ between real-time takes.

## Choose the look

Choose **grove** for more detail in close views. It uses original 64 × 64 textures for stonework, wood, grass, leaves, glass, lamps, copper, bookshelves and fabrics. The recorder uses mipmaps and trilinear filtering to reduce shimmer on distant blocks, deeper shading in corners and filmic tone mapping. It keeps the selected player skin and uses the same material artwork for the tutorial. Dynamic shadows stay off for CPU recording. Grove runs inside Juniper without a separate download.

Select Grove with `style=grove` in request.txt, `--style grove` in produce.py or the style menu in Actions. For local use run `JUNIPER_STYLE=grove JUNIPER_BUILDER=ember node art.cjs` from luanti. Rerun art.cjs with a different style to restore the previous look.

Use **woodland** for a classic pixel-block look. It adds original 16 × 16 grass edges, cutout foliage, large masonry courses, warm plank grain, clearer windows and a neutral nine-slot hotbar for play. The film camera keeps the HUD hidden. The default **juniper** style retains the existing terrain art.

Select the style in the manual Actions form or add a separate line below the idea and take number in request.txt.

```text
plan:moonrise
Take 7
style=woodland
skin=ember
```

The manual Actions form also has a skin selector. Ember uses a vermilion scarf, brass goggles and a sunset crest. Glacier uses turquoise, midnight blue and ice. Choose `original` to use the previous style-specific outfit. To supply your own, start with Builder.png from Studio, edit the pixel atlas and commit your PNG at `luanti/skins/custom.png` with `skin=custom`. Use a 64 × 32 Luanti atlas up to 256 KiB. The repository and artifacts are public. Use artwork you are comfortable sharing.

For local play run `JUNIPER_STYLE=woodland JUNIPER_BUILDER=ember node art.cjs` before building or copying the juniper mod. Run `JUNIPER_BUILDER=original JUNIPER_SKIN=ranger node art.cjs` to restore the base artwork.

## Underground builds

Use [the skylight base](plans/skylight-base.json) to see the full plan format. Add an optional `"excavation": {"x": -6, "z": -5, "width": 13, "length": 11, "depth": 6}` to a steps plan. X and Z mark the minimum corner. Width and length are at least 2. Depth is 1–12. Keep the whole footprint inside the rectangle. One removed block costs one of the 2,800 actions, including every layer. Use `air` only for cutting holes in boxes in the same step.

The builder digs real ground from the top down. Plan level 0 is the floor layer at Luanti Y = −depth. The grass surface stays at Luanti Y = −1. Step counts with unit `dug` describe ground removed. The shopping list and finished blueprints exclude those blocks. This supports open pits that can be roofed over. It does not support arbitrary tunnelling under an intact ceiling.

For an interior reveal add `room_view` inside `architecture`. Give integer `eye` and `target` coordinates, the floor block under the builder in `stand`, and a short movement vector in `slide`. Keep the camera path and its view clear. Use `python3 produce.py --check plans/skylight-base.json` to review the example without submitting a job.

## Planner modes

- `moonrise` or `Japanese mountain house` selects the example inn. `solstice` or `modern house` selects the full 728-action pool house.
- `large brick library with a blue roof`, `cafe`, `station`, `workshop`, `shrine`, `greenhouse`, `observatory` and `cottage` use the [hall and annex generator](atelier.py). It varies the roof, furnishing and feature by use. Explicit tiny requests use the compact pavilion.
- Other catalogue options include castle, lighthouse, tower, pyramid, bridge, pagoda, villa and pool. Options vary. Use `check` for an eight-block diagnostic.
- `ai:` invokes Qwen2.5-1.5B-Instruct on the runner CPU. Only use this mode on explicit request. The model selects parameters with a constrained grammar. If the model fails, planning stops. Matching is approximate. A highly specific subject needs an agent-authored custom plan. Check that the generated geometry matches every claim.
- The runner also accepts single-line plan JSON. Keep model requests under 650 characters and minified JSON under 50,000. Plans allow up to 64 chapters and 2,800 placement actions. Each capture has a 45-minute job budget. Keep the estimate practical by splitting repeated work into readable passes. Reduce redundant cuts before sacrificing detail. Never silently drop the tutorial.

## Local testing and the playable mod

Run `python3 -m unittest test_planner` from luanti with Node available. On Debian 13 x86-64 with the workflow dependencies, run `JUNIPER_SKIN=ranger node art.cjs`, then `IDEA='moonrise' python3 planner.py`. Run `python3 build.py --blueprint Blueprint.json --out result` and `python3 finish.py result`. For vertical, export JUNIPER_LAYOUT=portrait and use a new output folder for both commands. Only run the film mod through build.py in a fresh throwaway world. It replaces terrain and exits automatically.

For normal play use the Play export or install the generated juniper folder in Luanti's mods directory and enable it for Minetest Game. Creative mode includes the Workshop, a nine-slot hotbar, a 36-slot pack and selectable Pine, Clay and Tide outfits. All Juniper artwork is original. Changing the outfit in a local world does not alter the filmed character. The workflow uses Pine.

Art and UI are original Juniper designs. Media in game by Perttu Ahola, MirceaKitsune, Jordach and other [Minetest Game contributors](https://github.com/luanti-org/minetest_game/blob/2617ea9081882955f16a98bb0298fab656e351eb/LICENSE.txt). Retain the credits and [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) notice for recorded game footage.
