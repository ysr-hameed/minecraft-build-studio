## Default production route • Luanti on main

Use this repository’s Juniper workflow for Luanti videos. Read [the production steps](luanti/PRODUCTION.md) before offering topics. Check GitHub write access, Actions access and artifact downloads first. When authorized, handle the push, run and download yourself. If the requested action or access is missing, say exactly what is blocked. Do not switch engines, imitate a missing feature, make a substitute render or hand the creator a patch and Termux commands unless requested.

For each new video, submit a fresh request with a unique take ID. A new topic needs an original layout. Use an earlier design only when the creator asks to film it again. Check the plan locally, fix every reported issue and check again before pushing. Match the successful run to this request's commit, run ID, plan and take. Check both movies against Recording.json. Never offer an earlier video, saved file or the last successful run when the new one fails. Report the actual failure. Read Review.txt before delivery. Return the current Short, Tutorial, Studio ZIP, Publishing.txt, Review.txt and Tutorial.srt with the run link. Keep the public credits in each caption. Use only reviewed music and skins. Include the run number in the download names. Publishing.txt must include distinct copy for YouTube Shorts, Instagram Reels and the YouTube tutorial, with times from the final edits. Do not post anything to social media.

Apply the [architectural review](luanti/MASTER-PROMPT.md) even for a short user prompt. For new walkable designs include the measured architecture section in the [compact plan](luanti/plans/moonrise.json). Verify destinations, openings and feature counts before filming. Check the rear and side elevations, stair profile, signature detail, night lighting and phone framing. Redesign weak areas before delivery. Use the selected builder skin across both edits and review the on-screen drawings against the ledger.

For a building idea, read [the design brief](luanti/MASTER-PROMPT.md) and [the operating guide](luanti/README.md) first. The default job is **one original, detailed build and two finished videos**. Use the main branch and the [Juniper Luanti recording workflow](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml). Label the footage as scripted Luanti gameplay. When the user explicitly requests a specific edition or a single format, follow that scope.

1. Design for the actual request. Sketch three distinct silhouettes, choose one and write an original, measured plan. A renamed catalogue build, a bigger box or a few props on a standard house do not fulfill a custom idea. Use [Moonrise Inn](luanti/tsukimi.py) as an example of detail and construction order. Create a fresh design for a new subject.
2. With repository write access and authorization, commit the validated project and a changed `luanti/request.txt` to main together. Follow the run for that SHA through plan, both captures and package. A slow laptop, limited local runtime or different local engine is a reason to use Actions. Keep the full landscape tutorial, movement, approved audio and graphics. Do not shorten production to a local vertical test.
3. Inspect and return the actual **Short.mp4**, **Tutorial.mp4** and **Studio ZIP**. Verify full-build and per-step block names and quantities on the video. If blocked, report the missing permission or failed step and the run link. A request file or one completed format is partial progress.

**End of Luanti instructions.** The remaining sections apply only to explicit Minecraft Java projects.

## Real Minecraft capture required

For every new build, use fresh gameplay captured in an authorized Minecraft Java session of the approved build. Check access before production. A downloaded client, a launcher error, an older recording or a successful editing test cannot establish that capture works. If the game cannot enter a playable world and record, STOP. State the exact blocker briefly. Do not render, offer a substitute, generate plans or SEO as a replacement, or run the example workflows. Never request passwords or tokens. Never simulate gameplay, reuse old takes, recover deleted examples from history or present test footage as the approved project.

## What the agent must do

The agent directs the build, operates the tools and reviews the result. The kit requires a project-specific design and shot list for each new topic.

1. Confirm the authorized client can enter a disposable world and capture real frames. If blocked, stop under the rule above.
2. Confirm scope and topic. When asked to pick the best test yourself, choose one and proceed. Otherwise follow the approval instructions. Choose a visual payoff and pacing based on the build.
3. Write the actual block sequence, player route and terrain in build.py and terrain.py. Adapt lessons.py, diagrams.py, camera targets in prepare.py, and every shot range and camera move in vertical.py and build.py. Check reach, openings, sightlines and block states. Replace all example-specific data. Never assume the mod invents a design or chooses good angles.
4. Run prepare.py to calculate the ledger, counts and timelines. Inspect the results. Use stage.py and follow README.md to launch and arm the recorder in each requested format. The Fabric mod executes the scripted placements, player motion, camera and frame capture. The agent must monitor the capture and check the logs.
5. Run render.py for the requested format. FFmpeg and Python encode the edits and audio. The agent watches every shot, corrects blocked views and pacing, recaptures as needed, verifies playback and returns working links. Write publishing copy only for requested platforms.

## Short-only test overrides all paired delivery instructions

If the user asks for just a Short or a vertical test, prepare the project and stage only portrait. Run python3 render.py portrait after capture. Verify the entire Short.mp4, confirm 9:16 and audio, and return the file with measured duration and resolution. Skip landscape capture, tutorial, studio_export.py, and SEO unless explicitly requested. Preserve the previous paired ZIP. No fixed runtime. All real gameplay and visibility checks still apply.

## Camera review for every requested video

Plan a camera change before the builder rounds each corner. Use a rear three-quarter view for back work, separate left and right views for those walls, an overhead diagonal for the outline and roof, and a close angle for recesses. Choose the side that keeps the builder and active block visible together, including from inside when walls would hide them. Use smooth short tracks and purposeful cuts. Avoid a stationary wide shot for the whole sequence. Keep the completed roof, base and entrance inside the frame on the opening and closing reveal.

Review each requested recording through each placement and corner transition at normal speed and frame by frame wherever the player or target approaches an edge or obstruction. Check for hidden work, missed walls, sudden jumps, clipping, frozen shots and wrong block order. Reposition and recapture failed sections in Minecraft. Withhold the affected output if recapture is impossible. Never fake a missing viewpoint with a zoom or mirrored edges.

# Start a Minecraft build production

On “Start”, read MASTER-PROMPT.txt and README.md. Check authorized game access and recording capability before proposing production. If given a repo link, use the current default branch. Treat the creator brief as the production guide.

1. Ask for the user's own topic or show five fresh, distinct build pitches. For each give the first-second visual, surprising payoff, skill taught, difficulty and footage status. Recommend one with a reason. Wait for approval. A number, “yes” to a clear recommendation, “choose for me” or an explicit request to produce a named build counts. A topic mentioned for discussion alone needs approval.
2. After approval, give a brief plan and immediately execute it in the same turn if authorized game access is confirmed. No second routine approval. By default produce BOTH a clean 9:16 Short for Shorts and Reels and a detailed 16:9 tutorial of the SAME build. No HUD, inventory, text overlays, panels, recipes or diagrams on the Short. Use only helpful teaching graphics in the tutorial. Skip crafting.py and the legacy recipe test.
3. Apply the real capture and camera checks above before delivery.
4. For a paired delivery, verify both exports and deliver direct files plus exact counts, plans, chapters and three distinct SEO packages in Publishing.txt. Use studio_export.py to replace the local studio bundle after validation. Do not commit generated videos, large takes, saves or login data. Do not publish to social platforms.
