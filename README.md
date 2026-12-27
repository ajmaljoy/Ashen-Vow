# ASHEN VOW
**Six Wardens. One shattered kingdom.**
COMP706 Game Development - Assignment Two, Part Two (Design, Create, Implement and Demonstrate the Game)

Group: Anurag Rasal, Ahmad Amarkhil, Ajmal Joy

![Ashen Vow splash](previews/splash.png)

![Ashen Vow logo](previews/logo.png)

## Previews

![Storyboard — Tide level](previews/storyboard-tide-level.png)

![Storyboard](previews/storyboard-level.png)

![HUD storyboard](previews/storyboard-hud.png)

Full project archive (including all art, music and sound assets): [Ashen-Vow-Full-Project.zip](Ashen-Vow-Full-Project.zip)

Design presentation: [docs/Ashen-Vow-Part-1-Presentation.pptx](docs/Ashen-Vow-Part-1-Presentation.pptx)

---

## 1. How to open and run

1. Install **Godot 3.5.x (standard build)** from godotengine.org. Godot 3.6 also works. Do **not** use Godot 4: it will try to convert the project.
2. Open Godot, choose **Import**, select `project.godot` in this folder, then press **Play (F5)**.
3. The game starts at the **Loading Scene**, plays the **Introduction** on first launch, then shows the **Main Menu**.

The base resolution is 640x360 pixel art, scaled up to the window (1280x720 by default, or fullscreen from Inventory > Settings).

## 2. Controls

| Action | Keyboard / Mouse | Gamepad |
|---|---|---|
| Move | A / D or Left / Right | Left stick / D-pad |
| Jump / Double jump | Space (press again in mid-air) | A |
| Forge Hammer attack | J or Left Click | X |
| Dash (invulnerable) | Shift | RB / RT |
| Fire Strike (ranged) | K or Right Click | Y |
| Shield Break | Q | LB / LT |
| Climb vines | W / Up while touching a vine | Up |
| Swim | Space / W in water, S to dive | A / Up |
| Wind Gust glide | Hold Space while falling | Hold A |
| Talk / continue | E / Enter | B |
| Inventory (Map, Fragments, Abilities, Settings) | Tab / I | Select |
| Pause | Esc | Start |

**Demonstration shortcuts (for the tutor demo):** **F9** jumps straight to the current level's boss gate. **F10** defeats the current Warden instantly. Together they let you show every scene and boss quickly.

## 3. Scene checklist (marking schedule)

| Required scene | File | What it does |
|---|---|---|
| Loading Scene | `Scenes/UI/LoadingScene.tscn` | Real background loading with `ResourceLoader.load_interactive`, a progress bar, Kael hammering at an anvil with sparks, the destination title and a rotating gameplay tip. Used at boot and before every level. |
| Introduction Scene | `Scenes/UI/IntroScene.tscn` | Five-panel story cinematic (Ken Burns pans and zooms, letterbox, typewriter narration, screen shake on the shattering), then Kael's vow in the dialogue box and the logo reveal. Hold Esc to skip. Replayed from **Story** on the menu. |
| Main Menu and Help Scene | `MainMenu.tscn`, `HelpScene.tscn` | The menu matches the concept art: Kael on the cliff, banner, castle at dusk, Play / Story / Help / Rewards / About / Quit, and a level select showing best stars. Help has three tabs: Controls, How to Play and an annotated HUD Guide. |
| Boss (Final Level) Scene | `Scenes/Levels/Level6_ForgeHeart.tscn` | The Shattered Throne Room: a gauntlet that combines every mechanic, then the Warden of the Forge-Heart, a three-phase boss that cycles all five elemental attacks. |
| End Game Scene | `Scenes/UI/EndGameScene.tscn` | The six fragments orbit and fuse into the forge-heart, Kael's closing words, a final rank and lifetime statistics, and a scrolling credits roll. |
| Rewards / Achievement Scene | `Scenes/UI/RewardsScene.tscn` | 12 achievements (locked and unlocked trophies), best stars per level and lifetime stats. Saved to disk. |
| About Scene | `Scenes/UI/AboutScene.tscn` | Team, engine licence, asset sources, font credits, copyright statement and game-design references. |
| *(extra)* Game Over | `GameOverScene.tscn` | "The flame flickers...": rise again at the checkpoint, restart the level, or return to the menu. |
| *(extra)* Pause, Inventory, Level Complete | `PauseMenu.tscn`, `LevelComplete.tscn` | Pause menu; inventory with Map / Fragments / Abilities / Settings tabs (from the concept art); results screen with an animated star rating. |

## 4. The game world: 6 levels (4 + 2 for a three-person group)

| # | Level | Region | New ability (taught at a Shard Shrine) | Enemies | Warden |
|---|---|---|---|---|---|
| 1 | Warden of Ember | Forge District | Dash (+ Fire Strike before the boss) | Ash-forged Sentinel, Forge-Thrower, Cinder Hound, Cinder Bat | Slam shockwaves, fire volley, charge |
| 2 | Warden of Root | Overgrown Greenhouse | Climb | Thorn-Warden Pikeman, Thorn-Slinger, Venom-Stag, Thorn Wasp | Thorn volley, summons wasps, slam |
| 3 | Warden of Tide | Flooded Harbour | Swim | Drowned Marine, Harpoon-Marine, Reef Hound, Riptide Eel | Deluge rain (telegraphed), volley, charge |
| 4 | Warden of Stone | Collapsed Mountain Pass | Shield Break | Shield-Bearer, Rock-Cannoneer, Rock-Boar, Crag Bat | Heavy slam, rock rain, charge |
| 5 | Warden of Gale | Broken Sky-Bridges | Wind Gust (glide and updrafts) | Wind-Lancer, Gust-Caller (wind push), Sky-Stag, Storm-Hawk | Wind volley, rain, summons hawks, charge |
| 6 | Warden of the Forge-Heart (**final boss**) | Shattered Throne Room | All abilities | Elite variants of every type | 3 phases, all 5 patterns, element colours cycle |

Every level follows the same rhythm from the Part One design: a **safe arrival** that teaches the new ability, two or three **challenge sections** separated by forge-brazier checkpoints, then the **Warden's arena**. The gate slams shut, the camera pans to the boss, a title card appears, the fight begins, the shard drops, the "Fragment Reclaimed" banner shows, and the portal opens.

## 5. Game elements justified by theory

### Baron's cognitive flow (challenge kept in step with skill)
- **Clear goals:** an objective line in the HUD (e.g. "Cross the Forge District and find the Warden", then "Defeat the Warden of Ember", then "Step into the portal"), plus a title card at the start of each level.
- **Immediate feedback:** hit-flash, freeze-frame hit-stop, camera shake, hearts that "pop" when lost, a sound for every action, and checkpoint messages.
- **Balanced, rising challenge:** one new ability per level, taught safely at a shrine and signboard first, then tested. Enemy HP, boss HP (14 to 40) and music tempo (112 to 150 BPM) rise across the six levels.
- **Sense of control:** coyote time, jump buffering, variable jump height and dash invulnerability make failure feel fair.
- **Low frustration:** hazards cost one heart and return Kael to the last safe ledge. Checkpoints refill hearts. Death returns you to the last brazier with all collected sparks kept.
- **Telegraphed bosses:** every Warden attack has a wind-up pose, flash and roar, and the deluge shows red landing markers.

### Lazzaro's Four Keys
- **Hard Fun (fiero):** Warden fights, the optional 3-star challenge, par times, and achievements such as "Untouchable".
- **Easy Fun (curiosity):** spark trails that lead off the main path, high ledges reachable with new abilities, varied regions.
- **Serious Fun (relaxation / excitement):** the collection loop (sparks, shards), animated pickups, ambient particles and music for each region.
- **People Fun:** designed for couch spectating and demos. The level select and achievements support friendly score comparison.

### Reward systems (Hallford & Hallford classification)
| Type | In Ashen Vow |
|---|---|
| **Glory** (no gameplay effect) | 12 achievements, star ratings, final rank title, score from sparks and kills |
| **Sustenance** (helps you keep going) | Heart pickups (and occasional drops from enemies), checkpoint braziers that refill hearts |
| **Access** (opens new content) | Boss portal, the next level unlocked in level select, cracked walls opened with Shield Break, updraft routes |
| **Facility** (new abilities) | Dash, Fire Strike, Climb, Swim, Shield Break, Wind Gust: one per Warden |

### Cinematic techniques
Letterbox bars and a camera pan to reveal each boss; boss title cards; slow-motion and white flashes on a Warden's defeat; screen shake; a camera look-ahead in the facing direction; 3-layer parallax backgrounds; fade transitions between every scene; the story intro uses Ken Burns zooms and a typewriter narrator; the End Game shows the forge-heart reassembling.

### Objectives, instructions and feedback
Signboards (tutorial and lore), shrine dialogue, a 3-page Help scene, the HUD objective line and messages ("Checkpoint", "A portal has opened", "Cracked stone - use Shield Break"), and an inventory showing collected fragments and the current ability.

## 6. Art, sound and music (all custom-made)
- **Art:** every sprite, tile, background, icon, the logo and the UI was created by the team for this game. It is pixel art drawn with our own Python/Pillow tools, kept in `_SourceTools/`. No third-party art is used.
- **Music:** 10 original chiptune tracks (menu, intro, one per region, boss, final boss, victory), synthesised with our own NumPy generator.
- **Sound effects:** 30 original SFX (jump, swing, hits, dash, fire, shards, UI, boss roar and more), synthesised the same way.
- **Fonts:** Alagard and Romulus by Hewett Tsoi (free with credit), credited in the About scene.

## 7. Project structure
```
Assets/        Sprites (Player, Enemies, Bosses, Props, UI, FX), Tiles, Backgrounds, Audio, Fonts
Resources/     TileSets, SpriteFrames, Fonts, Theme, flash shader
Scenes/UI      Loading, Intro, MainMenu, Help, About, Rewards, EndGame, GameOver, HUD, Pause, Dialogue, LevelComplete
Scenes/Levels  Level1_Ember ... Level6_ForgeHeart
Scenes/Actors  Player, projectiles, Enemies/ (24), Bosses/ (6)
Scenes/Objects Spark, Heart, Shard, Checkpoint, Portal, MovingPlatform, Breakable, SignBoard, AbilityShrine, BossGate...
Scripts/       Autoload (GameState, AudioManager, SceneManager), Actors, Objects, Levels, UI
_SourceTools/  The Python generators used to create the art, audio and level layouts (ignored by Godot)
```
Autoloads: **GameState** (progress, abilities, achievements, save file `user://ashenvow_save.cfg`), **AudioManager** (cross-fading music, SFX pool), **SceneManager** (fades, loading screen, hit-stop, slow-motion, achievement pop-ups).

## 8. Changes from the Part One proposal (for Part Three "tracked changes")
- **6 levels instead of 7:** the Frost region was removed and the Forge-Heart Warden became Level 6, matching the 4 + 2 level requirement for a three-person group. Ice-slide was dropped with it.
- **Abilities are taught at the start of each region** (Shard Shrine) rather than unlocked after its Warden, so every level teaches its mechanic before testing it. Fire Strike is granted before the first boss.
- **Shield-Bearers** (Stone) and the final elite guards block frontal hits, giving Shield Break a combat purpose as well as breaking walls.
- Added a level-select screen, star ratings, par times, 12 achievements, a Game Over scene and an Inventory screen.
- Pause menu: Resume / Inventory / Retry Checkpoint / Controls / Main Menu.
