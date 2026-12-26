# Juniper for Luanti

This is a separate Luanti recording project for Minetest Game. It requires no Minecraft account and all output is Luanti footage. Existing Java tools at the repository root are independent.

On the studio/juniper branch, change the first line of request.txt to a supported build and commit. The public repository workflow runs only for changes to the request file or its own workflow. Use a second line for a new take number to repeat an idea. Public Actions logs and artifacts are visible to others. Keep personal data out of the request. The workflow produces a silent gameplay clip and a timeline. The playable map stays on the temporary runner.

Try `cove`, `tall red lighthouse with a garden`, `small stone castle`, or `check` for an eight-block diagnostic. The local planner recognizes selected keywords. It cannot implement arbitrary design instructions.

To run on a compatible Debian 13 x86-64 host, install the dependencies listed in the workflow, run `node art.cjs` and then `python3 build.py cove`. The game and display packages are checked against packages.json. The result includes World/Movie.mp4 and a separate Play save. The film mod replaces terrain and exits the game automatically. Only use it through build.py in a new throwaway world. For ordinary play copy the generated juniper folder to Luanti mods and enable it in Minetest Game in creative mode.

Art and UI are original Juniper designs. Media in game by Perttu Ahola, MirceaKitsune, Jordach and other [Minetest Game contributors](https://github.com/luanti-org/minetest_game/blob/2617ea9081882955f16a98bb0298fab656e351eb/LICENSE.txt). Retain the credits and [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) notice for recorded game footage.
