# Same start, different actions

DRAFT. Not frozen yet.

## The question

You can afford a fixed number of recordings of a robot doing something. Which way of spending them teaches a world model best what the robot's actions do?

- **Same start:** put the scene back to the same start and try a different action.
- **New start:** set up a new scene for every recording, and vary the action too.

**Example.** A robot pushes a box. With 960 recordings you can film 480 scenes with two different pushes each, or 960 scenes with one push each.

**The words used here**
- **World model:** an AI that looks at a picture and a planned push, and imagines what will happen.
- **Start:** one object in one place under one light. It also has things that no camera sees: how heavy and slippery the object is, and where its weight sits.
- **Usual push:** what the robot would normally do to bring the object to the goal. **Varied push:** the same, but changed at random in direction, touching point, speed and length.
- **Interval:** the range the true number most likely lies in (95%).

## What is already known

[EVIDENCE.md](EVIDENCE.md) has the sources. In short:
- In simulation, adding pairs from the same start helped small world models (Fork-JEPA, Do-JEPA). But the ordinary recordings there had little variety in their actions, and the numbers were not equal. So it isn't known if the *same start* helped, or only the *varied actions*.
- We found nobody who compares both at the same number, with the same kind of actions.
- Old statistics gives a hint. Trying several treatments on the same patient makes the difference between them clearer, if patients differ in ways nobody can see. But every new patient also teaches something new.

## Round 1: simulated pushes

**In simulation.** A physics simulator (MuJoCo) plays reality. So a "real" push here is a push in that simulator, and every push of the test can be done 10 times from exactly the same start.

- **The scene:** a small table, one of six kinds of object (box, disc, bar, T-shape, tall can, cup), and a flat paddle that pushes for up to 1.6 seconds. Light, table colour and camera differ a little from scene to scene.
- **What nobody sees:** friction, weight, and a load inside the object that can sit to one side. They stay the same when the scene is reset, because it is the same object.
- **A reset is not exact.** The object lands about 5 mm off in each direction, and turned by about 4 degrees. In real recordings of another lab we measured 4 to 7 mm.
- **The world model** has two parts. A **released eye** turns a picture into 96 numbers. It is a small JEPA, trained on 8,000 recordings of the usual pushes, and stays fixed. A **forecaster** learns only from the new recordings how a push changes these numbers. Real teams work like this too: V-JEPA 2-AC puts a new forecaster on a fixed eye. There are three eyes with different random starts.

**What the 960 recordings can be**

| Way | Recordings | Training |
|---|---|---|
| **Same start** (the idea) | 480 starts, 2 varied pushes each | half ordinary, half a **paired loss**: it compares the errors of the two pushes, so everything they share cancels out |
| **New start** (the main rival) | 960 starts, 1 varied push each | ordinary |
| **New start, other training** (the simplest fix) | the same recordings | also has to tell from its own forecast which push was made |
| **Usual pushes** | 960 starts, the robot's usual push | ordinary |
| **Same object, never put back** | 240 objects, 4 varied pushes each. Every push starts where the last one ended, so nobody resets anything | paired loss, by object |
| **Simulated same start** | like the idea, but in an ordinary simulator set up by hand, with some wrong guesses | as the idea |

Every way is done 24 times: 3 eyes x 8 separate sets of recordings.

**Reported beside them** (3 eyes x 4 sets):
- **The best a good engineer could do:** learn first from 3,840 free simulated recordings, then from the 960 new-start ones. Also the hand-made simulator alone, without any world model. Both have it easy, because that simulator uses the same physics engine as our reality.
- **Doing nothing:** no recordings. Then two pushes can't be told apart.
- **Other splits** of the 960: 2, 4 or 8 pushes per start, with and without the paired loss.
- **New start with 480 and with 1,920 recordings.** That shows what a gain is worth in recordings.

**The test:** 400 new starts that are in no recording, with 8 varied pushes each. And 600 new starts with one usual push each. Every push is really done 10 times.

**The scores**
- **Which push works?** "Works" means: the object ends within 2 cm of the goal and still stands. For two pushes from the same start whose real odds differ by 30 points or more: does the model see the better one end closer to the goal? Guessing gives 50%.
- **What does another push change?** The error in the predicted *difference* between where two pushes from one start end.
- **The second try:** the robot has tried one push from this start and seen the result. Which of the others works? The forecast for the others is corrected by the error that was just seen.
- **Elsewhere:** the error of the predicted end for the robot's usual pushes. Here same-start recordings have no home advantage.

### Pass marks

1. **Better at choosing.** At least 2 points more pairs right than with new starts, and the interval stays above zero.
2. **Better at what a push changes.** At least 2.5% less error than with new starts, and the interval stays below zero.
3. **Better at the second try.** At least 1 point more pairs right than with new starts, and the interval stays above zero.
4. **Not worse elsewhere.** On the usual pushes at most 5% more error than with new starts.
5. **Better than the other ways too.** At least 2 points more pairs right than each of: usual pushes, new start with other training, same object never put back, simulated same start. The interval stays above zero.

For 1, 2, 3 and 5 all three eyes also have to point the same way. The three gains are about what a quarter more recordings gave in practice.

## Round 2: harder

### 2a. Where should the idea be at its best? (in simulation)

If the idea loses in round 1, the strongest objection is that the setting was wrong for it. If it wins, that it only wins there. So the idea and the main rival are compared again in seven other settings, each with new recordings and new test starts (3 eyes x 6 sets, with many recordings 3 x 2):

| Setting | What changes |
|---|---|
| Nothing hidden | Every object has the same friction and weight, and no load |
| Much hidden | The hidden things differ about twice as much |
| Exact reset | The object is put back exactly, as only a simulator can |
| Sloppy reset | 10 mm off instead of 5, and turned by 9 degrees |
| Few recordings | 240 |
| Many recordings | 3,840 |
| One kind of object | Only boxes, so there is less to learn from new starts |

Marks 1, 2 and 3 are judged again in each one.

### 2b. Real robots

The [Mulligan evaluation runs](https://huggingface.co/datasets/mulligan/real-marker-d2-r05-eval) (MIT licence) are real runs of one robot arm on two tasks: put a marker into a holder, and thread a nut onto a peg. People put the object by hand at a recorded place, and then 2 to 4 robot programs tried it from that same start. The programs move differently, so these are real recordings of "same start, different actions".

**The question here:** *what does closing the gripper do?* A small network sees where the object was put, how the arm stands, the forces on it, and where the hand closes. It predicts, one second later, how wide the gripper is and how the outside forces on the seven joints have changed. That is a tiny world model of one moment, without pictures.

- **Same start:** it learns from 160 runs: 2 from each of 80 starts, half of the training with the paired loss. **New start:** 160 runs from 160 starts, one each. The programs are mixed in the same way.
- It is tested on starts that it hasn't seen: how wrong is the predicted *difference* between two runs from the same start?
- Rounds 00 and 01 of the data were used for practice. Rounds 02 to 05 are the test: 671 runs from 299 starts (marker) and 759 from 287 (nut). Their results were not looked at.
- **Agrees:** same-start training has at least 2.5% less error, and the interval stays below zero. **Disagrees:** the interval leaves no room for a gain of 2.5%. **Too weak to say:** anything else. Both tasks count together.

In a rehearsal with made-up results, this step was precise to about 1 point in each direction. It said "agrees" in 12 of 12 cases when 80% of the chance belonged to the start, and "disagrees" in 12 of 12 when it was 25% or less. In the practice rounds, 22% (marker) and 7% (nut) of what the network got wrong was shared by runs from the same start.

What it can't show: these runs were chosen by robot programs, not from a list of planned actions. And nobody knows if a gripper closing on a marker says much about spills.

## The verdict

One rule, applied by `code/round.py verdict`:
- **Holds:** all marks of round 1 are met, mark 1 is met in at least 4 of the 7 settings of round 2a, and real robots don't disagree.
- **Fails:** marks 1, 2 and 3 are all missed in round 1, mark 1 is missed in all seven settings, and real robots don't agree.
- **Mixed:** anything else, with the list of what was met and what was missed.

RESULTS.md opens with: how same-start recordings did against new-start recordings on each score, in round 1 and in each setting, what real robots say, and every way that did better than the idea.

## What I expect

@EXPECT@

## How this plan came about

The parts that a reader should know before believing any result:
- **The simulated world was changed three times before it could answer the question.** At first the objects were only a few dots wide in the picture, then a round finger pushed them so wildly that nothing could be learned. In these versions no way of recording was better than another, because the model learned almost nothing. Now it learns: with 240 recordings it gets about 57% of the pairs right, with 3,840 about 85%.
- **The form of the idea was picked on practice recordings.** 2, 4 and 8 pushes per start and paired losses of weight 0, 0.5 and 0.8 were tried. 2 pushes and 0.5 were chosen. @RIVALTRIES@
- **The pass marks were first written down before the final form was tried.** After it, two of them were changed in favour of the idea: from 5% to 2.5% less error, and the second try was added as a mark, with 1 point. Reason: doubling the recordings gives about 7 points at choosing, 8% less error in differences and 3 points at the second try. So the first marks asked for a very different amount on each score. Now each asks for about the same.
- **Every push of a pair is spread evenly** over the range of pushes, so two pushes from one start are more different than two random ones. That is part of the idea. The new-start pushes come from the same range.
- @CHECK@

## Limits known before the start

- It is one simulated scene with short pushes, a small world model and a fixed eye. A big model that has already seen millions of videos may learn differently.
- The eye was trained with labels (where the object is, how it is turned), which a real lab would have to measure.
- Every way pays the same for one recording here. In a real lab, putting an object back to the same place and putting a new one down cost about the same time. Letting the robot go on without any reset is much cheaper, and the test doesn't count that.
- The three eyes share their recordings. Only their random starts differ. The intervals cover new recordings and new test starts, not new eyes.
- No liquid and no cloth. The first draft wanted spills. A tipping can is the closest thing here, and it is rare.
- Real robots only get a check on one moment, with a tiny network without pictures.
- Whether anybody would buy such recordings needs people to ask. It isn't tested.

## Changes after this was frozen

None yet. Each one is logged with the time and the reason. A run that dies before it saves a result is repeated with the same code and the same recordings, and logged.
