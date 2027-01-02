# Minecraft Build Studio

**From an original build idea to a complete gameplay video.**

Minecraft Build Studio is an automated voxel-building video pipeline behind **BlockSaaz**. It plans original builds, records scripted gameplay with cinematic cameras, and produces Shorts, Reels and step-by-step tutorials through GitHub Actions.

[YouTube @blocksaaz](https://www.youtube.com/@blocksaaz) · [Instagram @blocksaaz](https://www.instagram.com/blocksaaz/) · [GitHub Actions](https://github.com/ysr-hameed/minecraft-build-studio/actions)

## Gameplay examples

| Hidden Hillside Workshop | Dragon Nether Portal | Lighthouse |
| :---: | :---: | :---: |
| [![Hidden Hillside Workshop gameplay video](https://i.ytimg.com/vi/u-djZf9of2w/mqdefault.jpg)](https://youtu.be/u-djZf9of2w) | [![Dragon Nether Portal gameplay video](https://i.ytimg.com/vi/aSzBljmvGYw/mqdefault.jpg)](https://youtu.be/aSzBljmvGYw) | [![Lighthouse gameplay video](https://i.ytimg.com/vi/cxSw-IWx10U/mqdefault.jpg)](https://youtu.be/cxSw-IWx10U) |
| [Tutorial](https://youtu.be/u-djZf9of2w) · [Short](https://youtube.com/shorts/MUhNvBzjhaA) | [Tutorial](https://youtu.be/aSzBljmvGYw) · [Short](https://youtube.com/shorts/UiDDnPb-llc) | [Tutorial](https://youtu.be/cxSw-IWx10U) · [Short](https://youtube.com/shorts/Wjtnrw70_E8) |

[Explore all builds on YouTube](https://www.youtube.com/@blocksaaz/videos)

## What it produces

- **Gameplay:** original block-by-block builds, animated builder movement, cinematic camera angles and finished-build reveals.
- **Shorts & Reels:** clean vertical edits for mobile viewing.
- **Tutorials:** landscape recordings with construction steps, material counts and illustrated blueprints.
- **Publishing kit:** gameplay thumbnails, captions, chapter timings and a downloadable project package.

## How it works

```mermaid
flowchart LR
    A[Build idea] --> B[Plan & validate]
    B --> C[Record gameplay]
    C --> D[Edit & review]
    D --> E[Export or publish]
```

## Get started

- **Custom build:** give your AI agent this repository and a build idea (or say `Start`). Follow [the production instructions](AGENTS.md) and [the Juniper workflow](luanti/PRODUCTION.md).
- **Daily builds:** see [automatic recording and scheduling](luanti/DAILY.md) and [YouTube / Instagram publishing setup](luanti/BLOCKSAAZ.md).
- **Development:** see the [Luanti engine guide](luanti/README.md) or [Minecraft Java capture reference](STUDIO-REFERENCE.md) for the separate experimental Java route.

---

The default workflow records scripted gameplay in **Luanti** (Minetest Game for custom builds and Mineclonia for daily builds), with AI-assisted planning and editing. Minecraft Java capture is a separate experimental route requiring an authorized game installation. This is an unofficial creator project.
