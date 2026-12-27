# Juniper for Luanti

Tell the agent a building idea and ask for both videos. The agent changes the first line of [request.txt](request.txt) on main. A different second line can request a retake. You can also run [Juniper Luanti recording](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) manually on main. Requests, logs and artifacts are public. Downloads expire after three days. Keep private data out of the request.

## What comes back

Choose the **Studio** artifact for the complete pair. The portrait and landscape artifacts are also available separately. Each video is a fresh scripted Luanti client recording in Minetest Game. No game login, personal laptop, paid inference key or music subscription is part of the workflow.

- **Short.mp4** opens on the finished build, compresses repeated work and ends with a lighting change. The camera is framed in a 720 × 1280 game window. No text or HUD is burned in.
- **Tutorial.mp4** uses a separate 1280 × 720 recording. It includes all construction stages and timed instructions. Both exports use 25 fps, stereo AAC and H.264.
- **Guide** contains instructions, timestamps, an action ledger, material counts, the subtitle source and a numbered map for each level. Material names in the game can differ from the planner's block IDs. Look up the Luanti node in Materials.csv.
- **Plan.json** and the two edit and event logs show the route, camera cuts and completed actions. The package job checks that both placement lists match before release.

The shared music cue in audio/Juniper.ogg was made with OpenAI Sound for this project. The editor changes its start point, loops it with a two-second crossfade and turns it down during building sounds. A new composition is not generated on each run.

## How ideas become plans

- Use `solstice` for the full 728-action modern house with a pool and handcrafted camera paths.
- Try `tiny copper observatory with a telescope and a garden`, `large brick library with a blue roof`, `greenhouse`, `cafe`, `workshop`, `shrine`, `station` or `cottage`. These share a pavilion design with selectable scale, materials, furnishing, roof and landscaping. A pool, path or garden can be requested.
- Other designs include a villa, modern house, cabin, lighthouse, castle, tower, bridge, pagoda, pyramid and pool. Options vary by design. Use `check` for a short diagnostic.
- Prefix a natural-language request with `ai:` to run Qwen2.5-1.5B-Instruct Q4_K_M on the planner CPU. Unknown ideas automatically try this route. The model chooses from the fields in [concept.mjs](concept.mjs). Named designs take priority. A novel idea may be approximated by a catalogue design. The model does not write executable code or claim to solve arbitrary architecture. A failed model download falls back to known designs.
- For an original shape, an agent or smaller model can put a single-line JSON plan in request.txt. Use [Build.schema.json](Build.schema.json) or the compact form below. The first chapter must be a foundation. Supply one or more boxes per chapter, each as block ID, X, Y, depth coordinate, width, height and depth. Y starts at zero. Positive depth faces the approach. The recorder flips depth to get Luanti Z. Each chapter supplies the actual teaching text. Use a fresh line only for the optional retake ID.

```json
{"title":"Reading nook","steps":[["foundation","Lay a 5 × 3 oak floor.",[["oak_planks",-2,0,-1,5,1,3]]],["shell","Build a two-high shelf at the back.",[["bookshelf",-2,1,-1,5,2,1]]],["roof","Cap the shelves with a dark beam.",[["dark_oak_planks",-2,3,-1,5,1,1]]]]}
```

Keep requests under 650 characters for the CPU model, or 50,000 for JSON. The workflow caps plans at 2,800 actions. Smaller designs film faster. Keep the number of camera cuts reasonable for the 20-minute capture timeout. The planner validates box bounds, supports and item IDs. The actor is animated separately from the invisible camera. It changes workstations between shots. Hard-to-reach custom plans may use Creative positions marked in the ledger. Watch the final result for clipping, framing and the intended design before publishing.

## Local testing and the playable mod

Run `python3 -m unittest test_planner` from luanti with Node available. On Debian 13 x86-64 with the workflow dependencies, run `JUNIPER_SKIN=ranger node art.cjs`, then `IDEA='tiny observatory' python3 planner.py`. Run `python3 build.py --blueprint Blueprint.json --out result` and `python3 finish.py result`. For vertical, export JUNIPER_LAYOUT=portrait and use a new output folder for both commands. Only run the film mod through build.py in a fresh throwaway world. It replaces terrain and exits automatically.

For normal play use the Play export or install the generated juniper folder in Luanti's mods directory and enable it for Minetest Game. Creative mode includes the Workshop, a nine-slot hotbar, a 36-slot pack and selectable Pine, Clay and Tide outfits. All Juniper artwork is original. Changing the outfit in a local world does not alter the filmed character. The workflow uses Pine.

Art and UI are original Juniper designs. Media in game by Perttu Ahola, MirceaKitsune, Jordach and other [Minetest Game contributors](https://github.com/luanti-org/minetest_game/blob/2617ea9081882955f16a98bb0298fab656e351eb/LICENSE.txt). Retain the credits and [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) notice for recorded game footage.
