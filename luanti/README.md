# Juniper for Luanti

Run **Juniper Luanti recording** from Actions on main with the build input `solstice` for the complete modern house. To start a take on main, commit a change to luanti/request.txt. The first line is a build idea. Use a second line for a take number to repeat an idea. Actions logs and artifacts are public. Keep personal data out of requests. The workflow retains two independent recordings with placement sounds, the camera edits, media notices and action logs for three days. Solstice also includes measured plans and timed instructions. The [production brief](MASTER-PROMPT.md) explains the build order, shot selection and review process. No game login is needed.

Solstice House uses 728 logged placement actions and 69 camera setups. The builder follows predefined walking paths at ground, floor and roof height. Each view is staged independently. The game uses the built-in walking and mining animations. The editor cuts between work areas, shortens the build and mixes steps and placement sounds from Minetest Game. The footage is scripted Luanti gameplay.

Other options include `cove`, `tall red lighthouse with a garden`, `small stone castle`, or `check` for an eight-block diagnostic. These use the earlier Creative flight controller. The local planner recognizes selected keywords.

For Debian 13 x86-64, install the dependencies listed in the workflow, run `node art.cjs` and then `python3 build.py solstice`. The game and display packages are checked against packages.json. The result includes World/Movie.mp4 and a separate Play save. The film mod replaces terrain and exits the game automatically. Only use it through build.py in a new throwaway world. For ordinary play copy the generated juniper folder to Luanti mods and enable it in Minetest Game in creative mode.

Art and UI are original Juniper designs. Media in game by Perttu Ahola, MirceaKitsune, Jordach and other [Minetest Game contributors](https://github.com/luanti-org/minetest_game/blob/2617ea9081882955f16a98bb0298fab656e351eb/LICENSE.txt). Retain the credits and [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) notice for recorded game footage.
