# Same start, different actions

A world model is an AI that imagines what a robot will do. It learns from recordings of the robot, and those cost time. So we asked: does it learn more if you put the scene back and try a second action, or if you set up a new scene each time? We compared both at the same number of recordings.

| | |
|---|---|
| Status | **Done, 1 January 2027. Verdict: mixed, and close to "fails".** Going back to the same start hardly helped. In none of ten simulated settings did it beat new scenes by as much as the plan asked for, and in five it was clearly worse at the robot's usual pushes. Not putting the object back at all was tried in three settings. It did about as well at choosing the right push, with a third of the handling, but worse at telling two pushes apart. On real robot runs, with a simple formula instead of a world model, no difference was seen, but that test was too weak to say |
| Has anyone done it? | Nearly. Others added same-start recordings in simulation and saw a gain. We found nobody who compared them with new scenes at the same number and with the same kind of actions |
| Score as a business idea, given on 28 December before the test | 2 out of 5: a research question, not a business |
| How it is tested | In simulation on a cloud machine: a paddle pushes objects. Plus 1,575 real robot runs that another lab published |

- [PLAN.md](PLAN.md): the question, the pass marks and how the plan came about
- [EVIDENCE.md](EVIDENCE.md): who is already close, with sources
- [RESULTS.md](RESULTS.md): what came out, what did better, and the check by other AI agents
- `code/` and `results/`

Idea 003 of 124 in [larcx-wm](https://github.com/larcx-wm). The research was done by AI agents on 28 and 31 December 2026 and 1 January 2027, so check a source before you quote it.
