# Challenges

## Challenge 1: the starter demo output disagreed with the written rules
- What happened? `python3 demo.py` printed `health [201, 500] => error`, but the rules say a 2xx at exactly 500 ms is healthy.
- What did you try first, and what did you observe? Ran `python3 -m unittest -v test_contract.ContractTests.test_health_01`: `AssertionError: 'error' != 'healthy'`.
- How did you find the cause? 
`health` only treated status 200 as success and ignored latency and everything else was `None`.
- What change resolved it? 
Rewrote `health` with the four-way rule; the threshold is strictly `> 500`.
- What would you do differently next time? 
Write the boundary test (`204, 500` and `204, 501`) before touching the code.

## Challenge 2: last three positions vs last three valid values
- What happened? 
The peak rule is easy to implement the wrong way: filtering negatives first lets an old valid value leak into the window.
- What did you try first? 
The guide example `peak([800, -1, -2, -3])` must be None, which a filter-first version would get wrong (it returns 800).
- How did you find the cause? 
Wrote that case as a test first.
- What change resolved it? 
Slice `[-3:]` first, then filter, then `max`.

## Challenge 3: the page used the wrong data for the peak
- `product.py` passed all latencies to `peak`. After fixing `peak` the supplied tests passed, but the page still would have shown the wrong number for long inputs. I found this by reading `product.py` while tracing the browser path, and fixed it by passing only what the contract defines (the function takes the last three itself, so the page now relies on it).

## Other challenges
Add your own notes here from running it on your laptop (anything that failed, your OS, port conflicts) before you submit.
