# Challenges

## Challenge 1 – Understanding incident detection

- **What happened?**

  The incident detection logic needed to distinguish between an isolated failure and two consecutive failures. It also needed to avoid counting the same incident repeatedly while failures continued.

- **What did you try first, and what did you observe?**

  I examined the sequence of checkout results and compared the expected incident behavior with the function output.

- **How did you find the cause?**

  The important part was tracking whether the previous check failed and whether an incident was already open.

- **What change resolved it?**

  I used state variables to track the previous check and the current incident. An incident is counted when a second consecutive failure occurs. A successful check resets the failure sequence and closes an open incident.

- **What would you do differently next time?**

  I would write small test scenarios for isolated failures, consecutive failures, and recovery before implementing the complete logic.

## Challenge 2 – Understanding slow responses

- **What happened?**

  A successful HTTP response can still be slow. It was important not to treat a slow successful response as a failed response for incident detection.

- **What did you try first, and what did you observe?**

  I compared the HTTP status and latency rules separately.

- **How did you find the cause?**

  Health classification and incident detection have different responsibilities. A response can be classified as slow while still being a successful response.

- **What change resolved it?**

  The incident detection input uses HTTP success status, while the health function also considers latency.

- **What would you do differently next time?**

  I would keep service success and response performance as separate concepts from the beginning.

## Other challenges – Verifying the complete application

I also needed to verify that the corrected workflow functions were connected properly to the browser interface.

I checked the data flow from browser input through `app.py` and `product.py` to the workflow functions. I then ran the automated tests and opened the local application to inspect the displayed results.

This helped confirm that the functions were not only passing tests but were also producing useful output in the application.


