# Contributing to Minecraft Build Studio

Thanks for helping improve the BlockSaaz build video pipeline. Start with the [README quick start](README.md#quick-start).

## Choose something to work on

- Improve original build plans, materials, placement order and architectural validation.
- Improve gameplay cameras, movement, visibility and educational video overlays.
- Fix local installation, recording, rendering or artifact verification.
- Improve tutorials, documentation or test coverage.
- Propose a portable, files-only workflow that can run safely outside the original repository.

For substantial changes, [open an issue](https://github.com/ysr-hameed/minecraft-build-studio/issues/new/choose) first so the maintainer can agree on the scope. Small typo fixes and focused bug reports are welcome.

## Development workflow

1. Fork the repository on GitHub for the contribution review process and clone your fork.
2. Create a branch (`git switch -c fix/descriptive-name`).
3. Make one focused change. Read [AGENTS.md](AGENTS.md) and the relevant engine guide before editing.
4. With Git, Python 3.10+ and Node.js available, install the dependencies and run the relevant offline checks:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   cd luanti
   python3 -m unittest test_planner
   python3 produce.py --check plans/moonrise.json
   ```

   For changes to a custom design, also run `python3 produce.py --check plans/your-build.json`. For camera or rendering changes, include a reviewed local sample from a disposable world when possible. For daily engine changes, run the relevant tests under `luanti/dragon/` and document the commands.

5. Commit the changes, push your branch to your fork, and open a pull request against the original repository's `main` branch. Explain what changed, why, and how you tested it.

## Safety and review

- Do not edit the production request or publish-date files for a normal contribution. Do not trigger hosted production or public uploads.
- Hosted Actions are currently restricted to the original public repository; forked contributions should use local validation.
- Never include tokens, credentials, personal worlds, capture logs containing private data, raw generated videos or unrelated binary files.
- Use original or authorized assets. Preserve third-party notices and credit actual footage. Do not describe scripted Luanti gameplay as native Minecraft gameplay.
- Keep requests and discussions constructive. Include reproducible steps, expected behavior and relevant redacted errors.

## Licensing

The repository does not yet include a project-wide LICENSE file. Do not assume it grants permission for independent redistribution or commercial reuse. See [third-party notices](THIRD-PARTY.md) and confirm reuse or contribution licensing with the maintainer before distributing derived work.

[Report a bug](https://github.com/ysr-hameed/minecraft-build-studio/issues/new?template=bug_report.md) · [Suggest a feature](https://github.com/ysr-hameed/minecraft-build-studio/issues/new?template=feature_request.md)
