# Minecraft Build Studio

**Automated Minecraft-style build timelapses, gameplay tutorials and YouTube Shorts.**

Minecraft Build Studio is an AI-assisted voxel build video generator behind **BlockSaaz**. Turn original building ideas into scripted gameplay, cinematic construction timelapses, illustrated material guides and vertical social videos using Luanti and GitHub Actions.

[Watch on YouTube](https://www.youtube.com/@blocksaaz) · [Instagram](https://www.instagram.com/blocksaaz/) · [Quick start](#quick-start) · [Contribute](CONTRIBUTING.md) · [Star this project](https://github.com/ysr-hameed/minecraft-build-studio)

## Gameplay examples

| Hidden Hillside Workshop | Dragon Nether Portal | Lighthouse |
| :---: | :---: | :---: |
| [![Hidden Hillside Workshop gameplay video](https://i.ytimg.com/vi/u-djZf9of2w/mqdefault.jpg)](https://youtu.be/u-djZf9of2w) | [![Dragon Nether Portal gameplay video](https://i.ytimg.com/vi/aSzBljmvGYw/mqdefault.jpg)](https://youtu.be/aSzBljmvGYw) | [![Lighthouse gameplay video](https://i.ytimg.com/vi/cxSw-IWx10U/mqdefault.jpg)](https://youtu.be/cxSw-IWx10U) |
| [Tutorial](https://youtu.be/u-djZf9of2w) · [Short](https://youtube.com/shorts/MUhNvBzjhaA) | [Tutorial](https://youtu.be/aSzBljmvGYw) · [Short](https://youtube.com/shorts/UiDDnPb-llc) | [Tutorial](https://youtu.be/cxSw-IWx10U) · [Short](https://youtube.com/shorts/Wjtnrw70_E8) |

[Explore all builds on YouTube](https://www.youtube.com/@blocksaaz/videos)

## Features

- **Build planner:** create original block-by-block designs with measured layouts and verified placement sequences.
- **Gameplay recording:** scripted builder movement, creative flight, camera direction and finished-build reveals.
- **Video automation:** vertical 1080 × 1920 Shorts and Reels, plus landscape step-by-step tutorials.
- **Build guides:** material counts, blueprints, subtitles, chapter timings and gameplay thumbnails.
- **Creator workflow:** GitHub Actions recording, downloadable Studio ZIPs and optional scheduled YouTube / Instagram publishing.

## How it works

```mermaid
flowchart LR
    A[Build idea] --> B[Plan & validate]
    B --> C[Record gameplay]
    C --> D[Edit & review]
    D --> E[Export or publish]
```

## Quick start

### 1. Explore and validate locally

You need Git, Python 3.10+, Node.js 22 (or a compatible version) and a local terminal. The following Linux/macOS shell commands set up the Python dependencies and run offline planner checks; they do not upload or publish anything.

```bash
git clone https://github.com/ysr-hameed/minecraft-build-studio.git
cd minecraft-build-studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

cd luanti
python3 produce.py --check plans/moonrise.json
python3 -m unittest test_planner
```

Study the [example build plan](luanti/plans/moonrise.json) and [plan schema](luanti/Build.schema.json). Create a new JSON plan with an original layout, materials and construction steps, then run `python3 produce.py --check plans/your-build.json`.

### 2. Record gameplay locally

The current recording runtime targets **Debian 13 x86-64 Linux**. With the [engine dependencies and setup instructions](luanti/README.md#local-testing-and-the-playable-mod) in place, try this example from `luanti/`:

```bash
JUNIPER_SKIN=ranger node art.cjs
IDEA='moonrise' python3 planner.py
python3 build.py --blueprint Blueprint.json --out result
python3 finish.py result
```

Use a new output directory for each take. For vertical video, set `JUNIPER_LAYOUT=portrait` before recording and follow the [local recording guide](luanti/README.md#local-testing-and-the-playable-mod). Always use disposable worlds, never personal game saves.

### 3. Run the hosted workflow (maintainers)

The [Juniper GitHub Actions workflow](https://github.com/ysr-hameed/minecraft-build-studio/actions/workflows/juniper.yml) is connected to the original public repository. If you have authorized write and Actions access, ask your coding agent to read [AGENTS.md](AGENTS.md) and create a build, or submit a checked custom plan with the GitHub CLI:

```bash
# From luanti/ in an authorized checkout
python3 produce.py --check plans/your-build.json
python3 produce.py --submit plans/your-build.json --style woodland --skin ember
```

The submit command pushes the approved plan and watches the recording run. Download the Studio artifact from the matching run (available for three days). For a files-only daily preview, use **Run workflow → build: daily** with a blank publish date.

> Forks and private repositories cannot run the hosted pipeline unchanged: it is intentionally restricted to the original public repository. Use local checks and recording, or propose a portable workflow improvement. Do not copy BlockSaaz credentials or enable publishing on a fork.

## Contribute

Build Studio welcomes suggestions and contribution proposals. Help improve build generation, camera movement, tutorial graphics, video rendering, documentation or local setup.

- [Report a bug](https://github.com/ysr-hameed/minecraft-build-studio/issues/new?template=bug_report.md)
- [Suggest a feature or original build idea](https://github.com/ysr-hameed/minecraft-build-studio/issues/new?template=feature_request.md)
- [Read the contribution guide](CONTRIBUTING.md) before opening a pull request.

If you find this project useful, consider starring it and sharing a build idea.

## Documentation

| Guide | Purpose |
| --- | --- |
| [Production workflow](luanti/PRODUCTION.md) | Custom builds, recording and artifact verification |
| [Luanti engine guide](luanti/README.md) | Local setup, cameras, planners and gameplay |
| [Daily automation](luanti/DAILY.md) | Scheduled builds and recovery |
| [Social publishing](luanti/BLOCKSAAZ.md) | Optional YouTube and Instagram integration |
| [Minecraft Java reference](STUDIO-REFERENCE.md) | Separate experimental Java capture path |

---

Default footage is scripted gameplay in **Luanti** (Minetest Game for custom builds; Mineclonia for daily builds), with AI-assisted planning and editing. Minecraft Java capture requires an authorized installation. This unofficial project is not affiliated with Mojang or Microsoft. See [third-party attribution](THIRD-PARTY.md). The repository currently has no project-wide license file.
