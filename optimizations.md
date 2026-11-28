# Optimizations

## Implemented
- peak() now only looks at the last 3 readings instead of the full history. The starter took max() of everything, which was both wrong and slower for long inputs. The slice makes it constant work no matter how long the recording is.
- incidents() goes through the list once (single pass) and only keeps 2 numbers in memory, the current streak and the total. No extra lists.
- health() checks timeout (None) first, so the code never crashes comparing None with numbers. Reliability fix more than speed.
- I kept all changes inside workflows.py so no other file had to change, which keeps the code easy to review.

## Considered but not implemented
- I thought about collecting all failure groups in a list first and then counting them, but that builds a list I don't need. The streak counter does the same thing with less memory, so I went with that.
- I also thought about making the 500ms threshold a constant or a config value. Left it as is because the evaluation fixes the rule at 500ms and the tests expect that.

## Future improvements
- The handover-note feature I am adding next, so the next engineer sees the open incident without reading the whole table.
- Show the incident open/close actions in the timeline on the page.
- With real infrastructure, stream the checks instead of replaying from a textarea, and store incidents in a database so history survives a restart.