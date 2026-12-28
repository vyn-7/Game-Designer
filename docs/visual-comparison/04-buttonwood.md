# Buttonwood

Build a complete, playable desktop browser game called Buttonwood. Use Three.js and JavaScript. Include all files and the exact local run command. Use original visuals. Keep the same layout on every run.

Create a cheerful handmade clay miniature of an orchard after harvest. Use a fixed three-quarter orthographic view with the whole board visible. Play as a small wind-up badger pushing two apple crates onto two packing mats.

Use this exact seven-column board. The top row is the far side. # is a solid hedge, . is clear ground, P is the player, C is a crate and X is a mat.

```text
#######
#.....#
#.X.X.#
#..#..#
#.C.C.#
#..P..#
#######
```

Arrow keys move one tile per press relative to the board. Up moves toward the far side. Push one crate only when its destination is free. No pulling or diagonal moves. Mats can be crossed. Make each crate visibly settle when it reaches a mat and show how many mats are occupied. Both occupied at once wins. Z undoes one successful move and R restarts. Keep every cell readable. No timer.
