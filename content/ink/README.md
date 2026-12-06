# Writing in ink

All of Saturday's dialogue, texts and object descriptions live here as `.ink` files, written in
[ink](https://www.inklestudios.com/ink/), inkle's narrative scripting language.

You can write in any text editor. [Inky](https://github.com/inkle/inky/releases), inkle's free editor,
shows a live, clickable preview of a scene as you type, which is the easiest way to test a conversation.
The official tutorial is [Writing with ink](https://github.com/inkle/ink/blob/master/Documentation/WritingWithInk.md).

## Conventions for Saturday

- One file per character or place: `parent.ink`, `sibling.ink`, `best_friend_texts.ink`, `neighbor.ink`, `bedroom_objects.ink`.
- Each conversation is a knot (`=== breakfast_call ===`).
- Every conversation declares how much of the day it spends with a tag on its first line, for example `# minutes: 10`.
- Speaker names go at the start of a line, followed by a colon: `Mom: You up?`

The game loads compiled ink through [inkjs](https://github.com/y-lohse/inkjs). Claude handles compiling and wiring scenes into the game.
