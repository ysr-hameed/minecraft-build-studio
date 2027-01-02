## Default production route • Luanti on main

Use this repository’s Juniper workflow for Luanti videos. Read [the production steps](luanti/PRODUCTION.md) before offering topics. Check GitHub write access, Actions access and artifact downloads first. When authorized, handle the push, run and download yourself. If the requested action or access is missing, say exactly what is blocked. Do not switch engines, imitate a missing feature, make a substitute render or hand the creator a patch and Termux commands unless requested.

For each new video, submit a fresh request with a unique take ID. A new topic needs an original layout. Use an earlier design only when the creator asks to film it again. Check the plan locally, fix every reported issue and check again before pushing. Match the successful run to this request's commit, run ID, plan and take. Check both movies against Recording.json. Never offer an earlier video, saved file or the last successful run when the new one fails. Report the actual failure. Read Review.txt before delivery. Return the current Short, Tutorial, Studio ZIP, Publishing.txt, Review.txt and Tutorial.srt with the run link. Keep the public credits in each caption. Use only reviewed music and skins. Include the run number in the download names. Publishing.txt must include distinct copy for YouTube Shorts, Instagram Reels and the YouTube tutorial, with times from the final edits. Do not post anything to social media.

Apply the [architectural review](luanti/MASTER-PROMPT.md) even for a short user prompt. For new walkable designs include the measured architecture section in the [compact plan](luanti/plans/moonrise.json). Verify destinations, openings and feature counts before filming. Check the rear and side elevations, stair profile, signature detail, night lighting and phone framing. Redesign weak areas before delivery. Use the selected builder skin across both edits and review the on-screen drawings against the ledger.

For a building idea, read [the design brief](luanti/MASTER-PROMPT.md) and [the operating guide](luanti/README.md) first. The default job is **one original, detailed build and two finished videos**. Use the main branch and the [Juniper Luanti recording workflow](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml). Label the footage as scripted Luanti gameplay. When the user explicitly requests a specific edition or a single format, follow that scope.

1. Design for the actual request. Sketch three distinct silhouettes, choose one and write an original, measured plan. A renamed catalogue build, a bigger box or a few props on a standard house do not fulfill a custom idea. Use [Moonrise Inn](luanti/tsukimi.py) as an example of detail and construction order. Create a fresh design for a new subject.
2. With repository write access and authorization, commit the validated project and a changed `luanti/request.txt` to main together. Follow the run for that SHA through plan, both captures and package. A slow laptop, limited local runtime or different local engine is a reason to use Actions. Keep the full landscape tutorial, movement, approved audio and graphics. Do not shorten production to a local vertical test.
3. Inspect and return the actual **Short.mp4**, **Tutorial.mp4** and **Studio ZIP**. Verify full-build and per-step block names and quantities on the video. If blocked, report the missing permission or failed step and the run link. A request file or one completed format is partial progress.

**End of Luanti instructions.** The remaining sections apply only to explicit Minecraft Java projects.

# Minecraft Build Studio

Give the agent this repository and say **Start**. Follow [the start instructions](00-START-HERE.md) and [master prompt](MASTER-PROMPT.txt). Check capture first. When available, offer five topics or take the creator’s idea, wait for approval and produce both videos.

## Real Minecraft capture required

For every new build, use fresh gameplay captured in an authorized Minecraft Java session of the approved build. Check access before production. A downloaded client, a launcher error, an older recording or a successful editing test cannot establish that capture works. If the game cannot enter a playable world and record, STOP. State the exact blocker briefly. Do not render, offer a substitute, generate plans or SEO as a replacement, or run the example workflows. Never request passwords or tokens. Never simulate gameplay, reuse old takes, recover deleted examples from history or present test footage as the approved project.

## Camera review for both videos

Plan a camera change before the builder rounds each corner. Use a rear three-quarter view for back work, separate left and right views for those walls, an overhead diagonal for the outline and roof, and a close angle for recesses. Choose the side that keeps the builder and active block visible together, including from inside when walls would hide them. Use smooth short tracks and purposeful cuts. Avoid a stationary wide shot for the whole sequence. Keep the completed roof, base and entrance inside the frame on the opening and closing reveal.

Review both recordings through each placement and corner transition at normal speed and frame by frame wherever the player or target approaches an edge or obstruction. Check for hidden work, missed walls, sudden jumps, clipping, frozen shots and wrong block order. Reposition and recapture failed sections in Minecraft. Withhold the affected output if recapture is impossible. Never fake a missing viewpoint with a zoom or mirrored edges.

## Keep the latest export

Run `python3 studio_export.py work/approved` from the kit root with the entire finished project, including the local portrait and landscape capture directories. When working directly in the kit, use python3 studio_export.py . instead. Include Short.mp4, Tutorial.mp4, Chapters.txt (MM:SS), Publishing.txt with three platform headings, Steps.txt, Blocks.csv, Materials.csv and Blueprints/*.png. The script checks both files and replaces only its own exports/Latest.zip after the new archive passes. Keep raw files and new exports out of Git. Remove your own temporary render directory after delivery. Git history retains any large files already committed.

## Capture checks and test data

Both production takes require the local Studio recorder's go marker, raw video, matching plan, site, timeline and logs/latest.log. After DONE, close Minecraft and render before reopening the world. The editor records local hashes in each mode's capture.json. Keep both mode directories until packaging. This checks consistency and catches accidental reuse. It cannot verify authorization or replace visual review. Never publish logs or game profiles.

The bundled pool-house data and offline workflows are manual software tests only. They cannot create fresh gameplay. Test packages are named Reference-Test.zip and expire on GitHub after seven days. Production agents must skip them. The existing cameras and dimensions are examples, never defaults for another build.

Run sha256sum -c SHA256SUMS in a fresh extraction before changing project files. Linux prerequisites include Python 3.10+, NumPy, Pillow, DejaVu Sans Bold, FFmpeg with libx264 and ffprobe.

## Plan a different build

Start with a separate fresh extraction. Edit build.py and terrain.py for placement order and site, lessons.py for the teaching text and palette, vertical.py for the portrait cuts and diagrams.py for the illustrations. Review director.py, reveal coordinates in prepare.py, block states in src/Studio.java and captions in render.py. The existing shot indices and dimensions are specific to this example.

Run python3 prepare.py to regenerate Blocks.csv, Materials.csv, Steps.txt, Blueprints, plan, cameras, shots.json and both capture folders. Step zero is the preinstalled lining. The other surroundings are counted separately. Validate the counts, paths and sightlines in the new world. See example/Publishing.txt for copy ideas.

## Record new footage

This experimental capture path needs a signed-in authorized Minecraft Java 1.21.1 installation, Java 21, a compatible Fabric Loader 0.16.14 profile, graphics support and FFmpeg on PATH. The included loader component alone cannot install the game or set up the profile. See THIRD-PARTY.md. The updated recorder was compiled but has not been tested end to end in a signed-in launcher.

**Use only a new disposable single-player world.** The mod changes terrain in a 35 × 35 area near (-50, 70, 69), teleports the player, changes held items and time, and places the project blocks. Never use personal saves or servers.

1. Run python3 stage.py portrait from the project root. This copies the API and just one recorder. Set both game directory and process working directory to the printed path. Use a 720 × 1280 framebuffer. Keep the window size fixed.
2. Launch the Fabric profile. Create a fresh Creative peaceful world named StudioTake. Enter third-person view with F5 and hide the HUD with F1. Check framing and terrain.
3. From the project root run python3 stage.py portrait --go and resume the game. Wait for DONE in the log, check grab.log and raw.mkv, then close the game. If capture never starts, check the exact save name and working directory. Never remove the save guard.
4. Run python3 render.py portrait. Repeat with landscape in place of portrait and a 1280 × 720 framebuffer. The editor expects one frame per timeline row at 24 fps. Other gameplay requires a separate edit matched to its timing.
5. Review the MP4s before sharing. Keep world, launcher, log and account files private.

Precompiled recorder jars are in mods/. For developers, rebuild.sh expects a local build directory with take/mods/api.jar, take/.fabric/remappedJars/minecraft-1.21.1-0.16.14/client-intermediary.jar and cp containing the colon-separated Java classpath relative to that directory. Run bash rebuild.sh /path/to/build-directory with JDK 21, unzip and zip. Supply your own legal local dependencies.

This is an unofficial creator project. No Minecraft client, game assets, accounts or login credentials are distributed.
