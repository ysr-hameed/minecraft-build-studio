# Minecraft Build Studio

**Give an agent this repository and say “Start”.** Read [the start instructions](00-START-HERE.md) and [master prompt](MASTER-PROMPT.txt). Pitch five ideas or accept the creator’s own topic. Wait for approval, then plan and produce both videos immediately when matching real footage is available.

| Source | Portrait Short | Landscape tutorial |
|---|---|---|
| Bundled pool house | Yes | Yes |
| Forest hut or jhopra | Run `python3 hut/render.py` | Needs a matching full build take |
| A new design | Requires matching footage or authorized Minecraft capture | Requires matching footage or authorized Minecraft capture |

The hut uses 15 shots of previously recorded scripted gameplay, portrait reframing, extended sky and grass and synthesized block sounds. The legacy recipe test is unrelated to building Shorts. Skip it.

## Keep the latest export

Run `python3 studio_export.py work/approved` with the finished project folder. Include Short.mp4, Tutorial.mp4, Chapters.txt (MM:SS), Publishing.txt with three platform headings, Steps.txt, Blocks.csv, Materials.csv and Blueprints/*.png. The script checks both files and replaces only its own exports/Latest.zip after the new archive passes. Keep raw files and new exports out of Git. Remove your own temporary render directory after delivery. Git history retains any large files already committed.

[Verify both studio exports](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/studio-pair.yml) tests the bundled pool house on main. It keeps the last uploaded pair from this workflow for up to seven days. Save the ZIP before running the next pair. There is no download detection. Both copies can coexist briefly. If cleanup fails, the old copy expires automatically. Separate legacy test artifacts expire independently. Never treat a test run as a new recording.

Create a vertical build film and a separate landscape tutorial. The example shows a 9 × 5 modern pool house with a deck and sunken pool. The player movement, placements and camera paths are scripted.

[Download the full kit](https://github.com/ysr-hameed/minecraft-build-studio/archive/refs/heads/main.zip) · [Creator brief](MASTER-PROMPT.txt) · [Agent instructions](CLAUDE.md) · [Framing sample](example/Framing-Reference.mp4)

## Edit the included gameplay offline

Download the whole ZIP and extract it. A single prompt file lacks the video parts. Run from the extracted project root in a fresh copy. Linux prerequisites are Python 3.10+, NumPy, Pillow, DejaVu Sans Bold, FFmpeg with libx264 and ffprobe. Install missing Python packages with python3 -m pip install -r requirements.txt if package access is available. Check integrity before editing.

~~~sh
sha256sum -c SHA256SUMS
python3 example.py
cd pool-edit
python3 render.py portrait
python3 render.py landscape
~~~

The script rejoins compressed recordings from example/takes, restores the original portrait timing and creates an isolated pool-edit folder. It refuses to overwrite an existing folder. Outputs are Short.mp4, Tutorial.mp4 and tutorial Chapters.txt. The editor adds generated placement sounds. Optional music.wav must be rights-cleared. The 20-second example edit illustrates one possible pace. Review the final results for framing, chapter timing and block visibility. The example source recordings predate the bundled recorder revision.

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
