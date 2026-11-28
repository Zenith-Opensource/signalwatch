# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1: timeout checks were crashing my code
- What happened? I wrote health() checking if status == "timeout", but 11 tests were erroring instead of failing.
- What did you try first, and what did you observe? I first thought the string check was right because the input csv says "timeout". But comparing None >= 200 throws a TypeError in python.
- How did you find the cause? I read product.py and saw the status() function converts "timeout" into None before health() ever sees it.
- What change resolved it? I changed the first condition to check for None instead of the string, and the errors went to zero.
- What would you do differently next time? Read how the caller prepares the data before writing the function, not just the raw input format.

## Challenge 2: the incidents streak logic
- What happened? My first tries were wrong. I tried checks.count(True), then a confusing loop comparing prev values, and both gave wrong answers.
- What did you try first, and what did you observe? Counting doesn't work because the order matters. [False, False, True, False, False] has 4 failures but only 2 incidents. My prev-compare version only worked by accident on one input.
- How did you find the cause? I made a list of 9 small test inputs with expected outputs (like [False] gives 0, [False, False] gives 1) and traced my code on paper against them.
- What change resolved it? I rewrote it with a simple streak counter: False grows the streak, True checks if the streak reached 2 and resets it, plus one last check after the loop.
- What would you do differently next time? Write the small test cases first, then the code. It saves a lot of confused debugging.
