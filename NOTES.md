# What I checked, and what the agent got wrong

## What the agent got wrong
- **It showed me a trimmed `verify.py` result.** The agent filtered the output down to a few PASS and FAIL lines.
  It did not look like the real `verify.py` output, so I asked for the full run. The full run showed 9 of 11
  checks passing, with the two failures I expected.
- **It reported a score that was true for the wrong branch.** The agent told me 10 of 11 checks passed. That was the
  `go-wild` branch. The branch I hand in is `main`, where `analyze.py` was still unfinished and the score was 9 of 11.
  I only saw this when I checked the hand-in list against `main`.
- **Its first push never reached GitHub.** The agent could not sign in to GitHub from its own shell. I did not believe
  the push had finished, asked how to check, and the check on GitHub showed only the original "Initial commit". I then
  pushed from my own terminal and confirmed my commit was there.
- **A design choice I had to understand.** For a car with no last-service reading, the agent made the report skip it in
  the average wear instead of counting it as 0%. I accepted that, because a car with no reading has unknown wear.

## What I checked before I accepted its work
- I had the tests run with `pytest`: all 3 original tests failed before the fix, and all pass after it.
- I insisted on the full `verify.py` output, not a summary. The wear fix shows in it: 14,900 km reads 99.3% instead of 0%.
- The 80% rule is untouched: `verify.py` confirms 15000 km and 80% in both the code and `settings.cfg`.
- I had the commit IDs on my computer compared with the ones on GitHub for both `main` and `go-wild`, and the
  repository was checked on GitHub to be Public.
- A hidden bug the tests did not catch: the miles constant was 1.609, which is km per mile, so distances came out about
  2.6 times too high. It is now 0.621371, and 100 km reads as 62.1 miles.

## What the data actually said
In the 120 labelled cars, total mileage and age do **not** predict a breakdown. Cars that broke down had almost the
same mileage as the others (about 53,400 km against 53,300 km) and the same age (5.9 years). The columns that do
separate them are km since the last service (effect size +1.06), average km per day (+0.63) and load factor (+0.53).
The risk score uses only those three. The score was built and tested on the same 120 cars, so it shows the idea
works but is not a forecast for new cars.
