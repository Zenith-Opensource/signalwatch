# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
The starter implementation used shortcuts that each looked plausible: exact status matching, `max` over every latency, and counting every failed check. The supplied contracts made the edge cases clear. I replaced them with ordered condition checks, a latest-three slice, and an explicit incident state machine. Next time I would write the boundary examples before implementing the shortcut.

## Other challenges
The requested `python3` command is not installed as a Windows command on this machine. `py -3` targets Python 3.11.9 and ran the same test suite successfully. The desktop browser controller also stopped before it could bind safely to the already-open Chrome page, so browser interaction could not be completed through that controller.
