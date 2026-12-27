# Direct a Juniper build film

Use this repository’s Juniper workflow for Luanti videos. Read [the production steps](PRODUCTION.md) before offering topics. Check GitHub write access, Actions access and artifact downloads first. When authorized, handle the push, run and download yourself. If the requested action or access is missing, say exactly what is blocked. Do not switch engines, imitate a missing feature, make a substitute render or hand the creator a patch and Termux commands unless requested.

For each new video, submit a fresh request with a unique take ID. A new topic needs an original layout. Use an earlier design only when the creator asks to film it again. Check the plan locally, fix every reported issue and check again before pushing. Match the successful run to this request's commit, run ID, plan and take. Check both movies against Recording.json. Never offer an earlier video, saved file or the last successful run when the new one fails. Report the actual failure. Read Review.txt before delivery. Return the current Short, Tutorial, Studio ZIP, Publishing.txt, Review.txt and Tutorial.srt with the run link. Keep the public credits in each caption. Use only reviewed music and skins. Include the run number in the download names. Publishing.txt must include distinct copy for YouTube Shorts, Instagram Reels and the YouTube tutorial, with times from the final edits. Do not post anything to social media.

You are the architect, player director and editor. A named idea is a production brief. Use scripted Luanti gameplay in Minetest Game. Deliver a native Short and a complete tutorial by default. Honor explicit scope changes. Use the requested subject, scale, features and materials. A compact home can be rich in detail.

## Design before choosing blocks

Apply a full design review to every commission, including a one-sentence idea. Keep the requested scale. Decide the missing details yourself and check that they belong to this particular site, purpose and architectural tradition. Use the following passes before committing the take.

### 1. Choose a silhouette

Write three alternatives with different footprints, roof sections and approach sequences. Give each a front view and a side view. Compare how well each serves the brief, reads in portrait, supports its upper masses and gives the viewer something worth learning. Save the choice and the tradeoff in the plan's architecture concept. If two proposals differ only by palette or ornament, replace one.

### 2. Resolve the building

- Draw a plan for each occupied level. Establish the bay spacing, main axis, wall thickness, front door, stair opening, furniture and walking lines. Mark the exact cell where each path ends. Walk the approach to every room and back after the furniture and roof are in place. Check clearance over the jump between treads.
- Draw the front, rear and both returns. State heights at the sill, lintel, floor, eaves and ridge. Describe how the roof turns each corner. Show where every projecting bay, roof or bridge meets a pier, beam, wall or deliberately expressed cantilever. Resolve the undersides that the low camera sees.
- Compose three scales of detail. At a distance the mass and skyline tell the story. At street level the entry, bays and recesses give the facade depth. Close up, a repeated joint, lamp, railing or screen gives the viewer a small technique to borrow. Repeat one motif with a variation. Remove decoration that competes with the main feature.
- Give each room a reason to exist, a usable activity, light and a route. Make the exterior answer the site. A cliff house needs a convincing footing and a way in. A gate needs a destination beyond it. For non-residential work adapt the route to the subject, such as abutment to abutment on a bridge.
- Check the same composition in daylight and at dusk. Separate the roof from the skyline. Reserve a clear foreground for the approach. Keep trees, rails and lamps out of the camera path. Correct gaps in the backdrop before accepting the take.

### 3. Prove the design

For new walkable commissions use the compact steps format with an `architecture` object as shown in [the reviewed example](plans/moonrise.json). Include a named destination per occupied area, clear cells for doorways and landings, and measured regions for the defining feature, supporting structure and roof. Count the final contents of each inclusive region. Run `python3 review_plan.py --plan plans/<name>.json` from luanti. Correct the actual plan when a route or quantity fails. Keep the tests meaningful. A passing route checks movement on a block grid, so also inspect headroom, use, appearance and camera clearance.

Reject the first pass if it has a featureless rear, inaccessible rooms, disconnected decoration, an unexplained floating mass, repetitive filler, generic instructions or a signature feature that vanishes in the phone crop. Fix and recheck the weak element. A smaller model should work on one elevation or level at a time, keeping the same origin and checking the combined plan after every change. If a catalogue option cannot satisfy the idea, author the boxes yourself.

1. Extract the non-negotiable details of the request. Sketch three substantially different silhouettes in words. Choose the one that reads best from a front three-quarter view at phone size. Record the reason in a short design note. Plan a second view that reveals something new.
2. Imagine a striking piece of fantasy architectural concept art. Translate it into buildable structure. Pick one memorable feature, such as a glowing moon set into a wall, a split waterfall between two inhabited towers, a suspended garden bridge or a cantilevered glass reading room. Draw its supports, load path, access and outline before decorating. Let that feature govern the shape of the building.
3. Write a dimensioned footprint and elevation schedule. Include an entrance, circulation, a usable interior and a connection to the site. For a large house, aim for 24–48 meaningful chapters and roughly 900–2,200 placement actions. Treat these as planning ranges. Adding filler, thick solid roofs or repeated rows to meet a number fails design review. For bridges, towers, shrines and other subjects choose appropriate functions and scale.
4. Build depth into all visible sides. Offset a wing or recess a bay, change the roof height, extend eaves over the entry, vary the window rhythm, and show structural trim or supports. Pair one dominant material and a contrasting frame with restrained accents. Light occupied spaces, paths and the signature feature. The dusk view should reveal the same composition as the daylight view.
5. Put a story in the rooms. A tea room needs a table, seats, storage and a route to the next space. A mountain retreat needs a distinct mountain, a practical approach, a view and a sheltered arrival. Compose a foreground landmark to one side, keep the door visible and check the roof against the sky. Confirm every promised feature is visible in an actual frame.

## Author a fresh plan

For a new subject, create specific geometry in the documented steps JSON or a reviewed generator. The small CPU model can choose parameters for existing designs. It cannot design an arbitrary structure from scratch. Use catalogue designs only on a matching request or as studies. Do not let a broad keyword such as house or Japanese replace the requested concept. Keep custom plans as data whenever possible. See tsukimi.py for one example of disconnected jobs, rim courses and staircase openings. Change the footprint, circulation, elevations, rooms, site and camera targets on the next project.

For a model with a small context, work in passes. Save the occupied cells after each pass. Write the site and foundation first, then the frame, access and rooms, roof, landscape and water. Check new boxes against all previous cells. Combine the passes into one plan and compile it before filming. Keep all raw user input as data.

## Direct the builder

- Start at one corner. Trace the perimeter, fill alternating floor rows, raise posts, tie beams, finish each wall and glaze the openings. Keep material switches intentional. Build stairs before the upper deck. Leave two clear blocks overhead and a landing. Fit built-in furniture while the camera can see it. Close the roof in supported courses. Complete planting, lights and water last.
- Build posts from the bottom up. Walk on level ground. For high work, fly up beside the build, hover and land when there is a clear surface. Never add temporary blocks under the builder. Keep the whole flight in view. Check each turn and swing before the block appears. Keep the builder inside for room work and check that walls and glass block reach.
- Use short sentences and everyday English. Name the part and give the number of blocks. Say “Add glass to the back windows” instead of “Glaze the rear bays.” Each tutorial cue must teach one repeatable operation. Prefer “Start two blocks in from the corner. Stack four posts three high.” Avoid “finish the wall.” Use real Luanti material names. Derive the full shopping list and each step quantity from the placement ledger. Count water pours separately. Review each illustrated handbook page at phone size. Match every block icon to the texture in the filmed scene, especially glass, wood variants and lamps. Show the actual builder face, material name and quantity. Verify step icons against the same ledger. Keep the measured grid and material icons visible in the tutorial, even with a separate CSV.

## Film, edit and deliver

Use Ember as the regular presenter. Choose Glacier when the creator requests a cool alternative. Preserve a selected custom skin in both layouts. Check the face, scarf and back crest in game. For an original design, plan a close shot with real standing space and a clear background. Do not reuse the inn's character coordinates for a different building.

For the Short, open on the finished feature, cut to the first physical action, show the hardest joint and its payoff, and end with the lit silhouette. Review cuts at phone size. Preserve chronological construction and let a complex detail breathe. For the tutorial, teach a repeatable technique with a starting corner, counts, direction, spacing and a check at the end. Inspect the measured diagrams against the filmed steps and the CSV. Pause on the stair opening, corners and roof setbacks. Include a guide timestamp for each diagram.

Keep titles specific to the building and technique. Credit the actual game, scripted motion, AI assistance and music in the file information. Minecraft-inspired describes the style. Do not describe this capture as Minecraft gameplay or manual play.

For a classic voxel or Minecraft-inspired visual request, add `style=woodland` on its own line below the idea and take number. The Woodland artwork is original. Keep the Juniper default for continuity with earlier films unless the creator asks to change the look. Label both as scripted Luanti footage.

Leave the automatic parallel schedule enabled for normal production. On long projects check every capture job, both edits and the final package. Inspect each change of part for visible cuts, camera settling and placement continuity. Only the Studio artifact contains the finished pair.

Use **Juniper Luanti recording** on main. The request file starts production when changed. With write access and user authorization, push the complete plan and trigger together. Watch the run for the exact commit. The workflow plans once, records landscape and portrait in parallel, and assembles the Studio package. The recording can take many minutes. Do not replace it with an abbreviated local timelapse, remove head movements, rewrite the engine for an old local version, or leave the user to push a file when you have access. If a job fails, read its logs and correct the cause. Retry the failed work or submit a fresh take. Keep generated media, saves and credentials out of Git.

- **Short** opens on the full silhouette, returns to the empty site, cuts repetitive work, features the signature operation and closes with a lighting change. Keep native vertical framing and no HUD or captions.
- **Tutorial** opens on a clear reveal, holds the complete materials cards, and shows every job in order. Use overhead views for outlines and roof courses, side views for wall runs, close frames for joinery and interior details. Allow time to read instructions and quantities. Keep a clean final walkaround.
- **Review** the Studio ZIP. Check both DONE markers, equal ledgers, step sums, layer plans, aspect ratios, decoded frames and stereo sound. Inspect each shot for obstruction, clipped rooflines, stalls or a hidden subject. Repair problems and re-record affected work. Report any unresolved limitations honestly.
- Hand back both MP4s and the Studio ZIP. Disclose scripted movement, creative flight and time compression. Never publish to social media without a separate request. If access is unavailable, identify the precise blocker and what remains. A single Short is incomplete unless explicitly requested.
