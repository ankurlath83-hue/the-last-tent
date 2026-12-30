# The 27th Circus

A first-person horror game with alien clowns, one chapter for each place. (It was called The Last Tent before.)

**Chapter 1, The Last Performance, part one:** a circus that vanished in 1999 is back. Get through the gate, turn on the power and walk into the big top. The Balloon Man hunts by sight. The Widow waits over your head and hates light.

Older shows, still open:

1. **Moonlight Park**: turn on four rides and catch the ghost train. The mannequins move only when you are not looking.
2. **The Rotten Circus**: find four fuses, start the generator and get out through the gate.
3. **The Laboratory**: find three samples and reach the lift. The Crawler is blind and hunts by sound.

**Play:** https://ankurlath83-hue.github.io/the-last-tent/

## On an iPhone
1. Open the link in Safari.
2. Tap Share, then **Add to Home Screen**.
3. Start it from the new icon and hold the phone sideways.

It also runs on Android phones and on a computer.

## Controls
| | Phone | Computer |
|---|---|---|
| Walk | Left thumb | WASD |
| Look | Right thumb | Mouse |
| Run | Push the stick far, or RUN | Shift |
| Take, hide, start | The gold button | E |
| Torch | LIGHT | F |
| Hold your breath | HOLD BREATH | Space |
| Crouch or creep | DUCK, or push the stick gently | C |
| Throw a bottle | THROW | Q |
| Pause | II | P |

## Folders
- `index.html`, `game.min.js`, `a/`: the game as it is played
- `src/game.js`: the readable code. To rebuild: `cd src`, `npm install`, `npm run build`

After changing any file, change the version text at the top of `sw.js` so phones fetch the new copy.

Built with three.js. The lettering is the Rye font (SIL Open Font License).
