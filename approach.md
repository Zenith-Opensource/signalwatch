# Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.

In SignalWatch project we have three bugs in its workflow function 

1)Health classification does not correctly identify healthy, is slow, error and giving timeout responses.

2)Peak latency does not correctly calculating the maximum valid latency from the last three checks.

3)Incident detection does not correctly identify consecutive failures and recoveries.


## Codebase map
List the files or modules you inspected and explain how data moves through the application.

list i insprcted are workflows.py which Contains health(), peak() and incidents()
|product.py in which i  Connected the input records with the workflow functions.


## Plan
Describe the implementation steps and why you chose them. Include important alternatives you considered.

divided assigment in many following steps:

1)Understand the existing project structure and read the assigned issues.

2)Run the original tests to understand the problemin the code.

3)Fix the health classification function.

4)Fix the peak latency calculation.

5)Fix incident detection using consecutive failure tracking.

6)Run the original test  after each fix.

7)Develop an additional feature called Shift Handover Report.

8)Write regression tests for the new feature.

9)Verify the complete project using the test suite.


## Implementation summary
Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together.

In Health classification Added conditions to identify timeout, error, slow and healthy responses.

In Peak latency Implemented the last-three-position rule and ignored negative latency readings.

In Incident detection Implemented consecutive failure tracking so an incident opens after two consecutive failures and closes after a successful check.


## Verification
List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful.



