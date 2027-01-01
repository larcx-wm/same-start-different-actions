# Results: Same start, different actions

Verdict: mixed

**In short:** you can afford a fixed number of recordings of a robot. Should you put the scene back and try a second push, or set up a new scene each time? Putting it back hardly helped. In none of ten simulated settings did it beat new scenes by as much as the plan asked for.

- **Choosing the better of two pushes:** a small clear gain in one setting, with 0.7 more pairs right out of 100. The plan asked for 2. No clear gain in the other nine, and a small clear loss in one of them, with many recordings (1.1 fewer).
- **Seeing how far apart two pushes end:** 1.3 to 4.5% less error in nine of the ten. The plan asked for 5%.
- **The robot's usual pushes:** clearly worse in five of the ten. About 5% more error in four of them, and 15.2% with few recordings.
- **Not putting the object back at all** did about as well at choosing in the three settings where I tried it, with a third of the handling. But it was clearly worse at the second point.
- **What did better at choosing:** a simulator built by hand, in every setting, though it had it easy. Twice as many recordings of new scenes, in the two settings that matter most, but they cost twice as much. In round 1, where the model starts from nothing, also a model that knew only 8,000 old recordings, and one that first learned from 3,840 simulated ones. And in two hard settings even a rule of thumb without any recording.
- **Real robots:** no difference seen, but the test was too weak to say. It was a small side test with a simple formula, not with a world model.

**Why "mixed" and not "fails":** the plan had three verdicts: "holds", "mixed" and "fails". Two settings matter most. In **round 1** the model starts from nothing. There same start brought no gain at choosing, 3.9% less error in differences and 4.5% more at the usual pushes. In the **small lab** the model already knows 2,000 old recordings, and the robot gets a new tool. There came the small gain at choosing. By the plan's rule even a small clear gain there rules out "fails".

**It is close to "fails",** for two reasons:
- **I, the AI agent that ran the test, added that part of the rule late.** It was before the test, but after the last practice run, which had shown +1.0 points in the small lab. A checker had asked only for a sentence about it. Without it the verdict is "fails".
- **The gain is not solid.** Afterwards the small lab was repeated with new recordings. The gain was then 0.5 points [−0.02, 1.1], just short of clear. With this run in place of the first one, the rule says "fails". Both runs together give 0.6 points [0.2, 1.0]. So there probably is a gain, but it is small.

**One thing speaks for "mixed": the way of averaging.** The frozen code counts big misses more, and I forgot to write that into the plan. With the plain average distance (afterwards), same start has 6.0% less error in round 1 instead of 3.9%. That would pass the plan's 5% mark, and so would two other settings. Then the verdict would be "mixed" even without the small lab's gain. But same start is then also clearly worse at the usual pushes in the small lab: 1.3% more error [0.4, 2.3], both runs together.

## What was tested

A world model is an AI that looks at a picture and a planned push, and imagines what will happen. It learns from recordings of a robot, and those cost time. We compared two ways to spend 960 of them:

- **Same start** (the idea): put the scene back and try a different push. That makes 480 scenes with two pushes each. The model also gets a special training on the difference between the two pushes.
- **New start** (the main rival): another object in another place, and another push, every time. That makes 960 scenes.

![Two ways to spend the same number of recordings](results/charts/two_ways.png)

**This is in simulation,** except for the real robot runs in [round 2b](#2b-real-robots). A physics simulator plays reality: a paddle pushes objects on a table. Each push of the test was done 10 times. A second simulator, built by hand with some wrong guesses, plays the one that a real lab would have. I call it the **hand-made simulator**.

**The scores**
- **Choosing:** a push works if the object ends within 2 cm of its goal and still stands. Of two pushes from the same start, does the model see which one works more often? Only pairs count where one push worked in at least 3 more of its 10 tries. That is about one pair in three. "2 points" means 2 more pairs right out of 100. Guessing gives 50.
- **Differences:** how wrong is the predicted difference between where two pushes end? In round 1 new start was off by 14.7 mm and same start by 14.1 mm. That is 3.9% less error.
- **Second try:** the robot has tried one push and seen the result. Which of the others works? This counts as a part of "differences".
- **Usual pushes:** how wrong is the predicted end of the push that the robot would normally do? Same-start recordings have no home advantage here.

Square brackets are 95% intervals: the true number most likely lies in there. "Clearly" means that the whole interval is on one side of zero. **"Afterwards"** marks numbers I thought of when the results were known. Trust them a little less. The [plan](PLAN.md) was frozen before any test recording existed.

## The numbers

Same start against new start, at the same number of recordings. For errors, minus is good. The words after the colon are the plan's answers. "Within the limit" is a pass.

**Old recordings** are ones that the lab already has, of the robot's usual pushes. In the last three rows the model has already learned from them, as in a real lab. **New tool:** a paddle less than half as wide, which the model has never seen.

| | Choosing, points. Needed: +2 | Differences, change in error. Needed: −5% | Second try, points | Usual pushes, change in error. Limit: +5% |
|---|---|---|---|---|
| **Round 1:** the model starts from nothing* | −0.2 [−1.2, 0.8]: not better | −3.9% [−5.1, −2.6]: a little better | +1.5 [1.0, 1.9] | +4.5% [2.2, 6.8]: worse |
| **Small lab:** 2,000 old recordings*, new tool | +0.7 [0.2, 1.2]: a little better | −1.7% [−2.5, −1.0]: a little better | +0.8 [0.5, 1.2] | +0.7% [−0.9, 2.3]: within the limit |
| **Big library, new tool:** 8,000 old recordings | +0.4 [−0.3, 1.1]: not better | −1.3% [−2.3, −0.3]: a little better | +0.3 [−0.1, 0.7] | −0.1% [−2.5, 2.4]: within the limit |
| **Big library, old tool** | +0.2 [−0.5, 0.9]: not better | −1.3% [−2.4, −0.3]: a little better | +0.2 [−0.2, 0.5] | +1.5% [−0.7, 3.7]: within the limit |

*This is about the part that imagines the push. The model's eye, the part that turns pictures into numbers, had learned from 8,000 old recordings in every setting. There were three such eyes.

**In the other six settings** ([round 2a](#2a-nine-harder-or-more-realistic-settings-in-simulation)) same start was never better at choosing, and with many recordings it was a little worse. The average over all ten is −0.2 [−0.5, 0.2] points at choosing, and −2.6% [−3.0, −2.1] error in differences (afterwards).

![Same start against new start](results/charts/same_against_new.png)

**The main ways at choosing.** Share of pairs right. **Bold: clearly better than same start.** "Worse": clearly worse than same start.

| Way | Round 1 | Small lab | Big library, new tool | Big library, old tool |
|---|---|---|---|---|
| Hand-made simulator, no world model | **92.4%** | **91.0%** | **91.8%** | **92.7%** |
| New start, four times as many recordings | – | **82.9%** | **85.2%** | 87.1% |
| The trained model, no new recordings | **85.1%** | 75.9% (worse) | 83.2% | 85.5% (worse) |
| An engineer: 3,840 recordings from the hand-made simulator, then new start | **82.4%** | – | – | – |
| New start, twice as many recordings | **80.2%** | **81.0%** | 84.2% | 86.8% |
| Same start in the hand-made simulator | 74.4% | – | – | – |
| New start, other training | 74.1% | – | – | – |
| New start | 73.6% | 79.7% (worse) | 83.5% | 86.2% |
| **Same start** | 73.4% | 80.4% | 83.9% | 86.4% |
| Rule of thumb, no recordings | 73.1% | 73.3% (worse) | 70.6% (worse) | 76.1% (worse) |
| Same object, not put back | 73.0% | 79.7% | 83.6% | – |
| The trained model, trained longer | – | 76.3% (worse) | 83.3% | 85.6% (worse) |
| Only usual pushes recorded | 71.4% (worse) | 78.2% (worse) | 83.4% | – |
| New start, half as many recordings | 65.1% (worse) | – | – | – |

- **Same object, not put back:** push the same object on from where it lies.
- **New start, other training:** the model also has to tell which push was made.
- **Rule of thumb:** the object moves as far as the paddle still moves after touching it. It is told the exact size, turn and place of the object.
- **The trained model** has learned only from the old recordings, 2,000 in the small lab and 8,000 elsewhere. In round 1 it chose better than every way that learns from 960 new ones.
- **The hand-made simulator** won everywhere, without a world model and without a recording. It has it easy: it uses the same physics engine as our "reality" and knows the object's shape.
- **More recordings** beat same start in round 1 and in the small lab. Four times as many also did with the big library and the new tool. But they cost twice or four times as much. With a big library, 960 new recordings hardly mattered for choosing. But they cut the error in differences by 10% with the new tool and by 6% with the old one.

Gains in the text come from the training runs that both ways share. So they can be up to 0.4 points off from what you get by subtracting here.

**At the robot's usual pushes,** new start was clearly better than same start in five of the ten settings: round 1, nothing hidden, much hidden, few recordings and many recordings. In round 1 every other way in the table was clearly better too, except the rule of thumb. With a big library and the old tool, even the trained model without new recordings was.

## What this means

This advice comes from one simulated scene with short pushes. Every new scene there had a new object. If you have only a few objects, new scenes may be worth less.

- **Vary the robot's actions.** At choosing, new scenes with varied pushes beat new scenes with only the usual pushes by 2.5 points in round 1 and by 1.6 in the small lab. Going back to the same start added little or nothing to that. So what helps is mostly the *different actions*, not the *same start*. It costs 4.7% more error on the usual pushes in round 1 and 2.6% in the small lab. With a big library and a new tool it didn't help choosing.
- **Use a new scene by default,** if setting one up costs about as much as putting the old one back.
- **Or don't put the object back at all.** At choosing that did about as well as both other ways. And somebody had to put an object in place only about 320 to 330 times per 960 recordings, not 960 times (afterwards). It is clearly worse at differences: in round 1 it had 2.5% more error than new start and 6.8% more than same start. In the small lab it was 1.3% and 2.9%. I didn't compare the ways at equal cost.
- **Same start can pay off in two cases:** if putting the scene back is clearly cheaper than setting up a new one. Or if your model has already learned from some old recordings, but not many (2,000 in the small lab), and you mainly want to compare actions. This is what 960 same-start recordings were worth, counted in new-start ones (afterwards, and rough). Above 960, same start is the better buy at equal cost:

| | Choosing | Differences | Usual pushes |
|---|---|---|---|
| Round 1 | 940 [870, 1,030] | 1,230 [1,160, 1,310] | 840 [780, 900] |
| Small lab, both runs | 1,330 [1,100, 1,610] | 1,580 [1,380, 1,820] | 820 [660, 970] |

The small lab's numbers look large because more recordings helped little there. Even twice as many gave only 1.3 points more at choosing and 2.2% less error in differences (both runs).

- **As a business I would not build on it.** In this test, ordinary varied recordings gave about the same, and they need no reset. Nobody was asked if they would pay.

## Round 1

**The plain question: 960 recordings, and a model that starts from nothing.** Same start and new start were trained 24 times each (3 eyes, 8 sets of recordings for each), the other ways 12 times.

For "holds", same start had to reach the three marks in the first row of [the big table](#the-numbers). It reached none. It also had to be better at choosing in at least 4 of the 9 other settings, the small lab among them. It was in none. And it had to beat these four ways at choosing, clearly and by 2 points:

| Same start against | Points at choosing | Met? |
|---|---|---|
| Only usual pushes recorded | +2.1 [0.7, 3.5] | Yes, just |
| New start, other training | −0.5 [−1.8, 0.7] | **No** |
| Same object, not put back | +0.5 [−0.6, 1.6] | **No** |
| Same start in the hand-made simulator | −0.9 [−2.1, 0.4] | **No** |

![All ways in round 1](results/charts/round1_ways.png)

- **Same start does see differences a bit better,** and that is what it is good for. In round 1 this didn't help it to choose the right push.
- **Why it is worse at the usual pushes:** probably because it has seen only half as many scenes. The more pushes per scene, the worse it gets: 10.3% more error than new start with 4 pushes, and 24.9% with 8. Choosing got worse too, by 2.1 and 6.3 points.
- **About a third of the gain in differences isn't about the same start** (afterwards). The two pushes of a pair were picked to be very different. With two random pushes the gain is 2.6% instead of 3.9%.

## Round 2

### 2a. Nine harder or more realistic settings, in simulation

The first three are in [the big table](#the-numbers). The other six start from nothing, like round 1. Normally the objects also differ in weight, in how slippery they are and in where their weight sits. No picture shows that, so it is hidden. And putting an object back misses by about 5 mm.

| | Choosing, points. Needed: +2 | Differences, change in error. Needed: −5% | Second try, points | Usual pushes, change in error. Limit: +5% |
|---|---|---|---|---|
| Nothing hidden: all objects are alike in this | −0.2 [−1.4, 1.1]: not better | −3.3% [−5.2, −1.5]: a little better | +1.3 [0.6, 2.0] | +5.2% [1.2, 9.2]: worse |
| Much hidden: they differ more | −0.5 [−2.1, 1.1]: not better | −4.5% [−5.9, −2.9]: a little better | +1.5 [0.7, 2.2] | +4.6% [0.8, 8.6]: worse |
| Exact reset: no miss | +0.4 [−1.1, 1.9]: not better | −3.8% [−5.9, −1.8]: a little better | +2.4 [1.5, 3.2] | +0.8% [−2.4, 3.9]: within the limit |
| Sloppy reset: misses by 10 mm | −0.2 [−1.6, 1.2]: not better | −2.0% [−3.3, −0.7]: a little better | +0.8 [0.2, 1.4] | +0.4% [−3.3, 4.0]: within the limit |
| Few recordings: 240 instead of 960 | −1.3 [−3.0, 0.5]: not better | −3.4% [−4.9, −2.0]: better than new start, but not than a rule of thumb | +1.7 [0.8, 2.7] | +15.2% [10.7, 19.7]: worse |
| Many recordings: 3,840 | −1.1 [−2.1, −0.03]: worse | −0.4% [−2.9, 2.1]: not better | −0.3 [−0.8, 0.2] | +4.7% [0.5, 8.8]: worse |

![All ways in the small lab](results/charts/small_lab_ways.png)

- **Was there room for a gain?** Some, but not for 2 points everywhere. Four times as many recordings were clearly better at choosing in all three settings with a trained model: +3.4 [2.5, 4.3] points in the small lab, +1.5 [0.3, 2.7] and +1.2 [0.2, 2.3] with the big library. So with the big library even that is below the mark. In the small lab, twice as many gave only 1.2 points [0.7, 1.8]. With few recordings and with much hidden the mark was out of reach too, as the plan had said. There the rule of thumb, without any recording, chose better than same start, by 17 and 7 points.
- **That comparison had a flaw that the plan didn't mention.** "Four times as many" was trained with 1,600 steps, all others there with 800. In the small lab I checked it afterwards: with 1,600 steps for new start too, four times as many is still 3.2 points better. With the big library I didn't check it.
- **Where does the small lab's gain come from?** (Afterwards, both runs together.) For differences, about half comes from the recordings and half from the special training on pairs. For choosing, only the training's part is clear: +0.4 [0.2, 0.5] points. It needs the pairs, too. The recordings' part is not clear: +0.3 [−0.1, 0.6].
- **Training longer is another way to see differences better** (afterwards). New start with twice the training steps had 1.6% less error in the small lab, about as much as same start gains. If both train that long, same start is still 1.5% ahead [0.5, 2.4]. But longer training made the usual pushes 1.7% worse.
- **Does it help because something is hidden?** Statistics says: trying two things on the same object helps when objects differ in ways nobody sees, and not when nothing is hidden. Here it cut the error in differences by 3.3% even with nothing hidden. With much hidden it was 4.5%. Whether that is really more is too close to say.

![All ways with a big library and a new tool](results/charts/big_library_ways.png)

### 2b. Real robots

Another lab published real runs of a robot arm that puts a marker into a holder or threads a nut onto a peg ([Mulligan](https://huggingface.co/datasets/mulligan/real-marker-d2-r05-eval)). Several robot programs tried it from the same recorded start. So the question was: two runs from one start, one succeeded and one didn't. Can a simple formula tell which one from the first 7 seconds? It learned from 160 runs, either two runs from each of 80 starts or one run from each of 160.

**The plan's answer: too weak to say.** It decides nothing, as planned.

| | Same start: pairs right | New start: pairs right | Difference, points |
|---|---|---|---|
| Both tasks, 628 pairs | 67.0% | 67.0% | 0.0 [−1.7, 2.5] |
| Marker, 276 pairs | 64.7% | 64.7% | 0.0 [−2.7, 4.1] |
| Nut, 352 pairs | 68.8% | 68.9% | −0.1 [−2.5, 3.1] |

- **The interval was wider than it had to be.** I had repeated the calculation too few times. With more repeats the difference is +0.1 [−0.8, 1.3] points (afterwards). That rules out a gain of 2 points, and by the plan's marks it would be "disagrees with the idea".
- **Two slips.** 71 of the 1,575 runs had already ended before the 7 seconds were over, and the plan had said to leave those out. And 52 of the 276 marker pairs compare runs from two different sessions, which the dataset's makers say not to do. Without them nothing changes: +0.1 [−1.3, 1.7] points (afterwards).
- **The start alone says little here.** Two runs from the same start ended alike in 57% (marker) and 62% (nut) of cases. From the programs' success rates alone you would expect 50% and 53% (afterwards).

## Independent check

Five AI agents checked the finished test, each on its own. A sixth tried to refute what they found and worked out the deciding numbers once more with its own code. Then three more read this page: one checked every number against the files, one attacked its framing, and one read it as an outsider. They are the same kind of AI that ran the test, so this is no outside review. No human has checked it.

**The numbers are right, and "mixed" is what the plan's rule gives.**
- **Scored again:** all ten settings, with code written from the plan's words.
- **Made again:** the setting with few recordings, with the same three eyes: recordings, training, predictions and scores. Everything came out the same, byte for byte, on the same machine.
- **Leaks:** none. No test start is in any training recording, and same start and new start always had the same number of recordings and training steps.
- **Repeated with new recordings:** the small lab. Every answer came out the same but one: the gain at choosing was no longer clear. That one answer decides the verdict. With the repeat alone it would be "fails".

| Small lab, same start against new start | Choosing, points |
|---|---|
| The test | +0.71 [0.17, 1.25] |
| The repeat (afterwards) | +0.54 [−0.02, 1.12] |
| Both together (afterwards) | +0.62 [0.24, 1.03] |
| The test, both ways trained twice as long (afterwards) | +0.55 [−0.04, 1.14] |

**What they changed here:** the page now says how close the verdict is to "fails". My first advice left out the way without putting the object back. And three percentages were the wrong way round. Two fresh agents then read the new version, and their points are fixed too.

**Not checked:** new eyes, a small lab whose eye also learned from only 2,000 recordings, and another machine.

`code/afterwards.py` works out the numbers marked "afterwards" from the files in `results/`.

## What this does not show

- **It is one simulated scene with short pushes and a small model.** A big model that has seen millions of videos may learn differently. Liquids and cloth were not tested.
- **The simulator told the model where the object was** at every moment while it learned. A real lab would have to measure that.
- **Every new scene had a new object.** A real lab has only a few objects, so new scenes may be worth less there, and same start may look better.
- **Every recording costs the same here.** I have no numbers for what a reset really costs.
- **The intervals cover new recordings and new test starts, not new eyes.** There were only three eyes, and all learned from the same old recordings.

**How it fits with others' work.** In [Fork-JEPA](https://arxiv.org/abs/2611.28350), also in simulation, same-start pairs raised success from 35% to 48% in a world with hidden zones. In its pushing world the full method gained only 2 points (92 to 94%), in two other worlds 14. The pairs came on top of ordinary recordings with one action per start, and the numbers were not equal. So it asked another question, and our result doesn't refute it. [EVIDENCE.md](EVIDENCE.md) has the details.

More limits are in the [plan](PLAN.md#limits-known-before-the-start).

## Changed after the plan was frozen

No pass mark, rule or test changed, and the verdict comes from the one planned scoring. Only the charts were changed, and one script was added for the numbers marked "afterwards". The [plan's log](PLAN.md#changes-after-this-was-frozen) has the times, and what turned out to be wrong or missing in the plan.

The file `results/real_raw.npz` is worked out from the Mulligan evaluation runs (MIT licence, [arXiv 2610.05882](https://arxiv.org/abs/2610.05882)).
