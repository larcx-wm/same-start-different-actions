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

## The scene, for all simulated rounds

**In simulation.** A physics simulator (MuJoCo) plays reality. So a "real" push is a push in that simulator, and every push of the test can be done 10 times from exactly the same start.

- **The scene:** a small table, one of six kinds of object (box, disc, bar, T-shape, tall can, cup), and a flat paddle that pushes for up to 1.6 seconds. Light, table colour and camera differ a little from scene to scene.
- **What nobody sees:** friction, weight, and a load inside the object that can sit to one side. They stay the same when the scene is reset, because it is the same object.
- **A reset is not exact.** The object lands about 5 mm off in each direction, and turned by about 4 degrees. In real recordings of another lab we measured 4 to 7 mm.
- **The world model** has two parts. A **released eye** turns a picture into 96 numbers. It is a small JEPA, trained on 8,000 old recordings of the usual pushes, and stays fixed. A **forecaster** imagines from these numbers what a push does. There are three eyes with different random starts.

**The test:** new starts that are in no recording, with 8 varied pushes each, and new starts with one usual push each. Every push is really done 10 times. Round 1 has 400 and 600 test starts, each setting of round 2a has 300 and 300.

**The scores**
- **Choosing.** A push "works" if the object ends within 2 cm of the goal and still stands. For two pushes from the same start whose success differs by 3 or more in 10 tries: does the model see the better one end closer to the goal? Guessing gives 50%.
- **Differences.** How wrong is the predicted *difference* between where two pushes from one start end? Beside it, the **second try:** the robot has tried one push and seen the result. Which of the others works? The forecast for the others is corrected by the error that was just seen. Both measure almost the same thing, so they count as one score.
- **Elsewhere.** How wrong is the predicted end of the robot's usual pushes? Here same-start recordings have no home advantage.

## Round 1: the plain question

A new forecaster learns **from nothing**, only from 960 new recordings. So what it knows comes from them.

| Way | The 960 recordings | Training |
|---|---|---|
| **Same start** (the idea) | 480 starts, 2 varied pushes each | half of the forecast loss is a **paired loss**: it compares the errors of the two pushes, so everything they share cancels out |
| **New start** (the main rival) | 960 starts, 1 varied push each | ordinary |

Both are done 24 times: 3 eyes, and for each eye 8 separate sets of recordings.

**The other ways** (12 times each):
- **Usual pushes:** 960 starts with the robot's usual push.
- **New start, other training** (the simplest fix): the model also has to tell from its own forecast which push was made.
- **Same object, not put back:** 240 objects, 4 varied pushes each. Every push starts where the last one ended. A person only helps when the object comes near the edge or falls, about 1 time in 8.
- **Simulated same start:** like the idea, but recorded in an ordinary simulator that an engineer set up by hand, with some wrong guesses. It has it easy here, because it uses the same physics engine and draws the same kind of pictures as our reality.

**Doing nothing, and the best a good engineer could do:**
- **A rule of thumb without any recording:** the object ends as far along the push as the paddle goes. The robot knows its own plan, so this is free.
- **The released forecaster:** a forecaster that learned from the 8,000 old recordings and gets no new ones. In practice it was better than every way that learns from 960 recordings. That is why round 2a starts from it.
- **An engineer** with free simulated recordings first (3,840), then the 960 new-start ones. And the hand-made simulator on its own.
- **New start with half and with twice as many recordings.** That shows what a gain is worth.
- **Other splits:** 2, 4 or 8 pushes per start, with and without the paired loss.

### The answers

Each comparison between same start and new start gets one of these answers. The numbers are the ones first written down.

| | Better | Not better | Otherwise |
|---|---|---|---|
| **Choosing** | at least 2 points more pairs right, the interval above zero, all three eyes the same way, and better than the rule of thumb | the interval ends below 2 points | too close to say |
| **Differences** | at least 5% less error, the interval below zero, all three eyes the same way, better than the rule of thumb, and clearly better at the second try | the interval leaves no room for 5% | "a little better" if it is clear but less than 5%, else too close to say |
| **Elsewhere** | | | "not worse" if the interval ends below 5% more error, "worse" if it is clearly worse, else not shown |

The same "choosing" answer is given for same start against each other way.

## Round 2: harder and more realistic

### 2a. Eight settings, in simulation

**The strongest objection to round 1:** nobody starts from nothing. So in the first two settings every way goes on from the released forecaster, and half of every batch are the old recordings, so that nothing is forgotten.

| Setting | What changes against round 1 |
|---|---|
| **New tool** (the realistic one) | The robot gets a paddle less than half as wide, which the released model has never seen. Every way goes on from the released model |
| **Old tool** | Every way goes on from the released model, on the job it already knows |
| Nothing hidden | Every object has the same friction and weight, and no load |
| Much hidden | The hidden things differ about 1.5 to 2 times as much |
| Exact reset | The object is put back exactly, as only a simulator can |
| Sloppy reset | 10 mm off instead of 5, and turned by 9 degrees |
| Few recordings | 240 |
| Many recordings | 3,840 |

Same start and new start are compared again in each one, with new recordings and new test starts (3 eyes x 6 sets, with many recordings 3 x 4). In the new-tool setting usual pushes and the same object, not put back, are there too. With a released model, "doing nothing" is that model as it is, and a control only trains it longer on the old recordings.

**Is it because of what is hidden?** The old theory says: no gain when nothing is hidden, and the most when much is hidden. That order is reported as an answer of its own.

### 2b. Real robots (reported, decides nothing)

The [Mulligan evaluation runs](https://huggingface.co/datasets/mulligan/real-marker-d2-r05-eval) (MIT licence) are real runs of one robot arm on two tasks: put a marker into a holder, and thread a nut onto a peg. People put the object at a recorded place, and then 2 to 4 robot programs tried it from that same start.

- **The question:** two runs from the same start, one succeeds and one doesn't. Which one? The model sees where things lie and the first 7 seconds of the motion.
- **The two ways:** a simple straight-line model learns from 160 runs. Same start: 80 starts with two runs each, with the paired loss. New start: 160 starts with one run each, with the same share of each robot program. It is tested on starts that neither has seen.
- **The recordings:** rounds 00 and 01 were for practice. Rounds 02 to 05 are the test: 692 marker runs from 250 starts and 883 nut runs from 299 starts.
- **The answers:** "agrees" at 2 points or more with the interval above zero, "disagrees" if the interval ends below 2 points, else "too weak to say". Also "too weak to say" if neither way gets 55% of the pairs right.

**Why it decides nothing:** in 48 rehearsals with made-up outcomes, the interval was about 5 points wide. So it can't see a gain of 2 points. 42 rehearsals ended with "too weak to say", 6 with "disagrees", none with "agrees".

**What was already seen:** while looking for data, a helper used the outcomes of marker round 05 for another question, and we saw how often each program succeeds. Nobody has looked at the comparison itself.

## The verdict

One rule, applied by `code/round.py verdict`:
- **Holds:** in round 1 same start is better at choosing and at differences, not worse elsewhere, and better at choosing than each of the four other ways. And it is better at choosing in at least 4 of the 8 settings, the new tool among them.
- **Fails:** neither in round 1 nor with the new tool is it better at choosing or at differences. And it is better at choosing in at most one of the 8 settings.
- **Mixed:** anything else.

"A little better" does not count as better.

RESULTS.md opens with: how same start did against new start in round 1 and with the new tool, on all scores; the other settings; every way that did better than the idea; and what real robots say.

## What I expect

**That the idea fails in simulation.** Written down from three practice runs from nothing and two with a new tool, before any test:
- **Choosing:** no gain. Practice gave +1.7, -0.8 and -1.9 points from nothing, and -0.2 and +0.6 with the new tool.
- **Differences:** a small gain, below the pass mark. Practice gave 4 to 5% less error from nothing, and 2% with the new tool.
- **More recordings beat better pairs.** Twice as many new-start recordings gave +6 points. The released forecaster alone was 12 points better than anything that learned from 960 recordings.
- **Hidden things:** practice did not show more gain with more hidden things, though the theory says so.

With these numbers I put the chance of "fails" at about 65%, of "mixed" at about 35% and of "holds" at almost nothing.

## How this plan came about

The parts that a reader should know before believing any result:
- **The way the forecaster starts decides the answer, and I changed it twice.** At first every way went on from a forecaster that already knew the usual pushes. No way was better there. Then I let it learn from nothing, and same start looked a little better at differences. A checker found that I had dropped the first design without saying so, and that the released forecaster beats everything in the second. So now both are in the test, and both are reported first.
- **The simulated world was changed before it could answer anything.** At first the objects were only a few dots wide in the picture. Then a round finger pushed them so wildly that little could be learned.
- **The form of the idea was picked on practice recordings:** 2, 4 or 8 pushes per start, and a paired loss of weight 0, 0.5 or 0.8. Two pushes per start with weight 0.5 did best. 4 and 8 pushes per start were worse. The rival got as much care: 4 settings of its training were tried, and the best one was given to the idea unchanged. Then 8 other forms of new start were tried ([rival_tries.py](code/rival_tries.py) and the checkers' own): pairs made of two random starts or of two starts that look alike, a loss with other weights, a weaker and a stronger version of the extra training, longer or slower training, bigger batches. None was clearly better at choosing than the plain one, so the plain one stays.
- **The pass marks were moved, and moved back.** I first wrote down 2 points and 5%. After practice showed 4 to 5% less error in differences, I lowered that mark to 2.5% and made the second try a mark of its own. The checkers called this fitting the marks to the result. They were right, so the first numbers count again.
- **The two pushes of a pair are spread evenly** over the range of pushes, so they differ more than two random ones. That is part of the idea. The new-start pushes come from the same range.
- **The load inside was visible at first** in about 3% of the pictures, as a dot that stuck out. It is never drawn now, and the eyes were trained again.
- **Three checkers looked for loopholes** in the first full draft, and a fourth agent tried to refute what they found. They reported 32 points. The big ones are in this list. The rest are small faults in the code, which are fixed: for example, the real-robot step had counted 50 places twice, and old recordings could be used again by mistake after a change in the code. @SECOND@

**What the test can see** (worked out from the scatter in practice): round 1 calls a true gain of 2 points at choosing "better" about half the time, and one of 3 points about 9 times in 10. A gain of 0 is called "better" less than once in 100 times, and "not better" about 3 times in 4.

## Limits known before the start

- It is one simulated scene with short pushes and a small world model. A big model that has seen millions of videos may learn differently.
- The eye was trained with labels (where the object is, how it is turned), which a real lab would have to measure.
- Every recording costs the same here. In a real lab, putting an object back and putting a new one down take about the same time. Going on without a reset is much cheaper, and the test doesn't count that.
- The three eyes were trained on the same 8,000 recordings. Only their random starts differ. The intervals cover new recordings and new test starts, not new eyes.
- No liquid and no cloth. The first draft wanted spills. A can that tips over is the closest thing here, and it is rare.
- The paired loss trains exactly what the difference score measures. The new-start way can't use it, because it has no pairs.
- Whether anybody would buy such recordings needs people to ask. It isn't tested.

## Changes after this was frozen

None yet. Each one is logged with the time and the reason. A run that dies before it saves a result is repeated with the same code and the same recordings, and logged.
