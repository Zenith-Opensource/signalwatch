# AI Tool Use

## Tool used

ChatGPT (OpenAI).

## How AI assisted

I used ChatGPT as a learning and development assistant while working on SignalWatch.

I asked for help with:

- Understanding the assignment requirements and expected workflow behavior.
- Understanding and debugging the `health`, `peak`, and `incidents` functions.
- Understanding how the application moves data between `workflows.py`, `product.py`, and `app.py`.
- Reviewing the incident detection logic and its edge cases.
- Planning the incident activity and handover report features.
- Preparing project documentation and verification steps.

## What I accepted or changed

I used the explanations and suggestions to understand the problems and work on my implementation. I reviewed the code and application behavior rather than relying only on suggested answers.

## How I verified the work

I ran:

```powershell
py -3 -m unittest discover -v
```

All 300 tests passed.

I also started the application using:

```powershell
py -3 app.py
```

I opened the local application in a browser and checked the replay summary, check timeline, incident activity, and handover report.

I am responsible for understanding and explaining the final implementation.


