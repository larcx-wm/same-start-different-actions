# Same start, different actions

**Draft, written 28 December 2026. Nothing has been run.** The pass marks below are a first suggestion. Settle them, write "Frozen" with the time here, and only then look at any test result.

Status: Not started

## The question
If you reset a real scene to the same start and try a different action each time, does a world model learn what actions do better than from ordinary varied recordings?

**Example.** A robot pours a weighed cup of water five ways, five times each. The model has to say which pours spill, and how often.

## Before any code
1. Ask ten world model teams if they would pay for the result.
2. Check that Positronic, or another robot-time service, accepts a fixed list of actions. Its guide doesn't clearly say so.
3. Try a simulated version first. It is nearly free and could end the idea early.

## The test
1. One spill task, one arm, one released world model.
2. 120 real runs as 10 starts x 4 actions x 3 repeats.
3. 120 ordinary varied runs of the same task, and a matching simulated set.
4. Train three copies the same way, one on each set. Score them on 60 real runs none of them saw.

What gets compared:
- **Ordinary varied runs**, the same number.
- **Simulated same-start runs**, the same number.
- **Real same-start runs.**

Half the 60 scoring runs are same-start and half are ordinary failures, so neither kind of training data has a home advantage. CureWM's best result had that problem.

## Pass marks (draft)
1. **Better.** Real same-start training beats both others at telling which action spills.
2. **Not a trick of the test.** It also isn't worse on the ordinary-failure half.
3. **Repeatable.** The three repeats of the same action agree often enough that the score means something. Write the floor down before running.

"Beats" means the 95% interval of the difference stays above zero, resampling whole starting scenes, not single attempts. Any miss is reported as a miss.

## It's wrong if
Real same-start training doesn't clearly beat both others.

## Where it can run
A small simulated version, yes. The real one needs robot time (about $3,600 at list price, plus setup). This is an estimate, not measured.

## Not checked yet
- Whether scripted actions are accepted.
- How many repeats are needed. In one study, repeated real trials agreed only 71% of the time.

## Changes after this was written
None yet. Log each one with the time and the reason.
