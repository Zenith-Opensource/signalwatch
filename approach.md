# Approach

## Problem understood
There were some bugs due to which 250 test cases were failing. All of the problems and the expected behavior were listed in issues.md. I just need to rewrite some functions in workflows.py so they deliver the expected output.

## Codebase map
index.html is the page template. style.css controls spacing, colours and table layout. app.py receives the
form, reads the rows and sends back HTML. product.py connects the inputs to workflows.py, where the
three intentional bugs live. The results are calculated in Python each time you submit the form.