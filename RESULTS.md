# Results: Same start, different actions

Verdict: mixed

**In short:** putting the scene back to the same start and trying another push hardly helped. In ten simulated settings it never reached a pass mark. In round 1 and in the small lab, twice as many recordings of new scenes were clearly worth more.

**Why "mixed" and not "fails":** in one of the ten settings, the small lab, same start was clearly better at choosing the push that works, but only by 0.7 points. The plan asked for 2. The plan's rule says that even a small clear gain there rules out "fails".

**It is close to "fails":**
- **I added that line of the rule late,** after the last practice, which had shown +1.0 points in the small lab. An AI checker had asked only for a sentence about it. Without the line the verdict is "fails".
- **The gain is not solid.** Afterwards the small lab was repeated with new recordings. The gain was then 0.5 points [−0.02, 1.1], just short of clear. With this run in place of the first one, the rule says "fails". Both runs together give 0.6 points [0.2, 1.0]. So there probably is a gain, but it is small.
- **One thing speaks for the idea.** The plan's score for differences counts big misses more. With the plain average distance, same start has 6.0% less error in round 1 instead of 3.9%. That would pass the 5% mark, and the verdict would be "mixed" even without the small lab's gain.

## What was tested

A world model is an AI that looks at a picture and a planned push, and imagines what will happen. It learns from recordings of a robot, and those cost time. So how should you spend a fixed number of them?

- **Same start** (the idea): put the scene back and try a different push. 960 recordings are 480 scenes with two pushes each.
- **New start** (the main rival): a new scene and a new push every time. 960 recordings are 960 scenes.

![Two ways to spend the same number of recordings](results/charts/two_ways.png)

**Everything is in simulation,** except the real robot runs in [round 2b](#2b-real-robots). A physics simulator plays reality: a paddle pushes objects on a table. Each push of the test was done 10 times.

**The scores**
- **Choosing:** of two pushes from the same start, does the model see which one works better? Counted in pairs out of 100. "2 points" means 2 more pairs right. Guessing gives 50.
- **Differences:** how wrong is the predicted difference between where two pushes end?
- **Second try:** the robot has tried one push and seen the result. Which of the others works? It counts as part of "differences".
- **Usual pushes:** how wrong is the predicted end of the push that the robot would normally do? Same-start recordings have no home advantage here.

Square brackets are 95% intervals: the true number most likely lies in there. "Clearly" means that the whole interval is on one side of zero. **"Afterwards"** marks numbers I thought of when the results were known. Trust them a little less. The [plan](PLAN.md) was frozen before any test recording existed.

## The numbers

Same start against new start, at the same number of recordings. The words after the colon are the plan's answers.

| | Choosing, points more. Needed: 2 | Differences, error. Needed: 5% less | Second try, points more | Usual pushes, error. Allowed: 5% more |
|---|---|---|---|---|
| **Round 1:** the model starts from nothing | −0.2 [−1.2, 0.8]: not better | 3.9% less [2.6, 5.1]: a little better | +1.5 [1.0, 1.9] | 4.5% more [2.2, 6.8]: worse |
| **Small lab:** 2,000 old recordings*, new tool | +0.7 [0.2, 1.2]: a little better | 1.7% less [1.0, 2.5]: a little better | +0.8 [0.5, 1.2] | 0.7% more [−0.9, 2.3]: at most 5% worse |
| **Big library, new tool:** 8,000 old recordings | +0.4 [−0.3, 1.1]: not better | 1.3% less [0.3, 2.3]: a little better | +0.3 [−0.1, 0.7] | 0.1% less [−2.4, 2.5]: at most 5% worse |
| **Big library, old tool** | +0.2 [−0.5, 0.9]: not better | 1.3% less [0.3, 2.4]: a little better | +0.2 [−0.2, 0.5] | 1.5% more [−0.7, 3.7]: at most 5% worse |

*The model's eye, the part that turns pictures into numbers, learned from 8,000 old recordings there too. Only the part that imagines the push learned from 2,000.

**In the other six settings** it was never better at choosing, and with many recordings it was a little worse. The average over all ten is −0.2 [−0.5, 0.2] points at choosing, and 2.6% less error in differences [2.1, 3.0] (afterwards).

![Same start against new start](results/charts/same_against_new.png)

**What did better than the idea.** Pairs of pushes in the right order. **Bold: clearly better than same start.**

| Way | Round 1 | Small lab | Big library, new tool | Big library, old tool |
|---|---|---|---|---|
| Hand-made simulator, no world model | **92.4%** | **91.0%** | **91.8%** | **92.7%** |
| New start, four times as many |  | **82.9%** | **85.2%** | 87.1% |
| The trained model, no new recordings | **85.1%** | 75.9% (clearly worse) | 83.2% | 85.5% (clearly worse) |
| An engineer: 3,840 simulated recordings, then new start | **82.4%** |  |  |  |
| New start, twice as many | **80.2%** | **81.0%** | 84.2% | 86.8% |
| Simulated same start | 74.4% |  |  |  |
| New start, other training | 74.1% |  |  |  |
| New start | 73.6% | 79.7% (clearly worse) | 83.5% | 86.2% |
| **Same start** | 73.4% | 80.4% | 83.9% | 86.4% |
| Same object, not put back | 73.0% | 79.7% | 83.6% |  |
| Rule of thumb, no recordings | 73.1% | 73.3% (clearly worse) | 70.6% (clearly worse) | 76.1% (clearly worse) |
| The trained model, trained longer |  | 76.3% (clearly worse) | 83.3% | 85.6% (clearly worse) |
| Usual pushes | 71.4% (clearly worse) | 78.2% (clearly worse) | 83.4% |  |

- **The hand-made simulator** won everywhere, without any world model and any recording. It has it easy: it uses the same physics engine as our "reality" and knows the object's shape.
- **The trained model** had learned from 8,000 old recordings of the usual pushes. In round 1 it beat every way that learns from 960 new ones. 73% is no more than the rule of thumb gets without any recording. (The rule is told the exact size, turn and place of the object.)
- **More recordings** beat better pairs in round 1 and in the small lab. With a big library, new recordings hardly mattered at all.
- **At the robot's usual pushes,** new start was clearly better than same start in five of the ten settings.

**Real robots:** no difference seen. Both ways picked the better of two real runs in 67% of pairs. By the plan's rule this is "too weak to say".

## What this means

- **Vary the robot's actions.** At choosing, new scenes with varied pushes beat new scenes with the usual pushes by 2.5 points in round 1 and by 1.6 in the small lab. Going back to the same start added little or nothing to that. So what helps is mostly the *different actions*, not the *same start*. It costs 4.4% more error on the usual pushes in round 1 and 2.4% in the small lab (afterwards: the small lab's two runs together). With a big library and a new tool it didn't help choosing.
- **Use a new scene by default,** if setting one up costs about as much as putting the old one back.
- **Same start can pay off in two cases:** if putting the scene back is clearly cheaper than setting up a new one, or if you already have a trained model and only want to compare actions. This is what 960 same-start recordings were worth, counted in new-start ones. More than 960 speaks for same start (afterwards, and rough):

| | Choosing | Differences | Usual pushes |
|---|---|---|---|
| Round 1 | 940 [870, 1,030] | 1,230 [1,160, 1,310] | 840 [780, 900] |
| Small lab, both runs | 1,330 [1,100, 1,610] | 1,580 [1,380, 1,820] | 820 [660, 970] |

- **Or don't put it back at all.** Pushing the same object on from where it lies did about as well at choosing as new start and as same start. And somebody had to put an object in place only about 330 times per 960 recordings, not 960 times. It is clearly worse at differences: 6.4% more error than same start in round 1 and 3.2% in the small lab. I didn't compare the ways at equal cost.
- **As a business I would not build on it.** A customer gets about the same from ordinary varied recordings, which anybody can make. Nobody was asked if they would pay.

## Round 1

**The plain question: 960 recordings, and a model that starts from nothing.** Each way was trained 24 times (3 eyes, 8 sets of recordings each). The other ways 12 times.

| Same start against new start | Needed for "holds" | Result | Met? |
|---|---|---|---|
| Choosing | 2 points more, clearly | −0.2 [−1.2, 0.8] | **No** |
| Differences | 5% less error, clearly | 3.9% less [2.6, 5.1] | **No** |
| Usual pushes | clearly at most 5% more error | 4.5% more [2.2, 6.8] | **No** |
| Choosing, against usual pushes | 2 points more, clearly | +2.1 [0.7, 3.5] | Yes, just |
| ... new start, other training | 2 points more, clearly | −0.5 [−1.8, 0.7] | **No** |
| ... same object, not put back | 2 points more, clearly | +0.5 [−0.6, 1.6] | **No** |
| ... simulated same start | 2 points more, clearly | −0.9 [−2.1, 0.4] | **No** |

![All ways in round 1](results/charts/round1_ways.png)

- **Same start does see differences a bit better.** That is what it is good for, and it was clear in nine of the ten settings (1.3 to 4.5% less error). It didn't help to choose the right push.
- **Why it is worse at the usual pushes:** it has seen only half as many scenes. The more pushes per scene, the worse it gets: 10.3% more error than new start with 4 pushes and 24.9% with 8. Choosing got worse too (−2.1 [−3.5, −0.8] and −6.3 [−7.7, −4.9] points).
- **About a third of the gain in differences isn't about the same start** (afterwards). The two pushes of a pair were picked to be very different. With two random pushes the gain is 2.6% instead of 3.9%.
- **With the plain average distance** (afterwards), the answer for differences would be "better" in round 1, with nothing hidden and with an exact reset. By the same measure same start is a little worse at the usual pushes in the small lab, with 1.3% more error [0.01, 2.7].

## Round 2

### 2a. Nine harder or more realistic settings, in simulation

The first three are in [the big table](#the-numbers). There every way goes on from a model that is already trained, as in a real lab. These are the other six, which start from nothing:

| | Choosing, points more. Needed: 2 | Differences, error. Needed: 5% less | Second try, points more | Usual pushes, error. Allowed: 5% more |
|---|---|---|---|---|
| Nothing hidden | −0.2 [−1.4, 1.1]: not better | 3.3% less [1.5, 5.2]: a little better | +1.3 [0.6, 2.0] | 5.2% more [1.2, 9.2]: worse |
| Much hidden | −0.5 [−2.1, 1.1]: not better | 4.5% less [2.9, 5.9]: a little better | +1.5 [0.7, 2.2] | 4.6% more [0.8, 8.6]: worse |
| Exact reset | +0.4 [−1.1, 1.9]: not better | 3.8% less [1.8, 5.9]: a little better | +2.4 [1.5, 3.2] | 0.8% more [−2.4, 3.9]: at most 5% worse |
| Sloppy reset | −0.2 [−1.6, 1.2]: not better | 2.0% less [0.7, 3.3]: a little better | +0.8 [0.2, 1.4] | 0.4% more [−3.3, 4.0]: at most 5% worse |
| Few recordings (240) | −1.3 [−3.0, 0.5]: not better | 3.4% less [2.0, 4.9]: better than new start, but not than the rule of thumb | +1.7 [0.8, 2.7] | 15.2% more [10.7, 19.7]: worse |
| Many recordings (3,840) | −1.1 [−2.1, −0.03]: worse | 0.4% less [−2.1, 2.9]: not better | −0.3 [−0.8, 0.2] | 4.7% more [0.5, 8.8]: worse |

**Clearly worse at the usual pushes,** as the plan asks me to say: round 1, nothing hidden, much hidden, few recordings and many recordings.

![All ways in the small lab](results/charts/small_lab_ways.png)

- **Was there room for a gain?** Yes. Four times as many recordings were clearly better at choosing in all three settings with a trained model: +3.4 [2.5, 4.3] points in the small lab, +1.5 [0.3, 2.7] and +1.2 [0.2, 2.3] with the big library. But in the big library even that is below the 2 points asked for.
- **That comparison had a flaw that the plan didn't mention.** "Four times as many" was trained with 1,600 steps, all others there with 800. In the small lab I checked it afterwards: with 1,600 steps for new start too, four times as many is still 3.2 points better. With the big library I didn't check it.
- **Where does the small lab's gain come from?** (Afterwards, both runs together.) For differences, about half comes from the recordings and half from the special training on pairs. For choosing it can't be settled: +0.3 [−0.1, 0.6] points from the recordings and +0.4 [0.2, 0.5] from the training, which needs the pairs.
- **Simply training longer did as much for differences.** New start with twice the training steps had 1.6% less error in the small lab, same start 1.7% (afterwards). But longer training made the usual pushes 1.7% worse.
- **Twice as many new scenes beat same start at choosing** in the small lab, by 0.8 points [0.1, 1.5], and by 0.9 in the repeat (afterwards).
- **Does it help because something is hidden?** The old theory says: no gain if nothing is hidden, the most if much is hidden. The gain in differences was 3.3% and 4.5%. That is too close to say.

![All ways with a big library and a new tool](results/charts/big_library_ways.png)

### 2b. Real robots

Another lab published real runs of a robot arm that puts a marker into a holder or threads a nut onto a peg ([Mulligan](https://huggingface.co/datasets/mulligan/real-marker-d2-r05-eval)). Several robot programs tried it from the same recorded start. So the question was: two runs from one start, one succeeded and one didn't. Can a simple formula tell which one from the first 7 seconds? It learned from 160 runs, either two runs from each of 80 starts or one run from each of 160.

**The plan's answer: too weak to say.** It decides nothing, as planned.

| Pairs in the right order | Same start | New start | Difference, points | The plan's answer |
|---|---|---|---|---|
| Both tasks, 628 pairs | 67.0% | 67.0% | 0.0 [−1.7, 2.5] | too weak to say |
| Marker, 276 pairs | 64.7% | 64.7% | 0.0 [−2.7, 4.1] | too weak to say |
| Nut, 352 pairs | 68.8% | 68.9% | −0.1 [−2.5, 3.1] | too weak to say |

- **The interval was wider than it had to be.** I had repeated the calculation too few times. With more repeats (afterwards) the difference is +0.1 [−0.8, 1.3] points. By the plan's marks that would be "disagrees with the idea", because a gain of 2 points is then ruled out.
- **Two slips.** 71 of the 1,575 runs had already ended before the 7 seconds were over, and the plan had said to leave those out. And 52 of the 276 marker pairs compare runs from two different sessions, which the dataset's makers say not to do. Without them nothing changes: +0.1 [−1.3, 1.7] points (afterwards).
- **The start alone says little here.** Two runs from the same start ended alike in 57% (marker) and 62% (nut) of cases. From the programs' success rates alone you would expect 50% and 53% (afterwards).

## Independent check

Five AI agents checked the finished test, each on its own. A sixth tried to refute what they found and worked out the deciding numbers once more with its own code. They are the same kind of AI that ran the test, so this is no outside review. No human has checked it.

**The numbers and the verdict stand.**
- **Scored again:** all ten rounds, with code written from the plan's words. The saved numbers are right.
- **Made again:** the setting with few recordings, from nothing: recordings, training, predictions and scores. Everything came out the same, byte for byte, on the same machine. A few other training runs were repeated too, with identical results.
- **Leaks:** none. No test start is in any training recording, and both ways always had the same number of recordings and training steps.
- **Repeated with new recordings:** the small lab. Every answer came out the same but one: the gain at choosing was no longer clear.

| Small lab, same start against new start | Choosing, points |
|---|---|
| The test | +0.71 [0.17, 1.25] |
| The repeat | +0.54 [−0.02, 1.12] |
| Both together | +0.62 [0.24, 1.03] |
| The test, both ways trained twice as long | +0.55 [−0.04, 1.14] |

**What they changed on this page:** how close the verdict is to "fails", and that my late line in the rule decided it. That the way of averaging matters. The extra training steps of "four times as many". The two slips and the too wide interval with real robots. And the cheapest way, not putting the object back, which my first advice left out.

**Not checked:** new eyes, a small lab whose eye also learned from only 2,000 recordings, and another machine.

`code/afterwards.py` works out every number marked "afterwards" from the files in `results/`.

## What this does not show

- **It is one simulated scene with short pushes and a small model.** A big model that has seen millions of videos may learn differently. Liquids and cloth were not tested.
- **The simulator told the model where the object was** at every moment while it learned. A real lab would have to measure that.
- **Every new scene had a new object.** A real lab has only a few objects, so new scenes may be worth less there, and same start may look better.
- **Every recording costs the same here.** I have no numbers for what a reset really costs.
- **The intervals cover new recordings and new test starts, not new eyes.** There were only three eyes, and all learned from the same old recordings.

**How it fits with others' work.** In simulation, [Fork-JEPA](https://arxiv.org/abs/2611.28350) got a larger gain from same-start pairs, but added them on top of ordinary recordings with one action per start. In its own pushing world the full method gained only 2 points (92 to 94%). So our result fits better than it contradicts. [EVIDENCE.md](EVIDENCE.md) has the details.

More limits are in the [plan](PLAN.md#limits-known-before-the-start).

## Changed after the plan was frozen

No pass mark, rule, model or test changed, and the verdict comes from the one planned scoring. Charts were changed, and one script was added for the numbers marked "afterwards". The [plan's log](PLAN.md#changes-after-this-was-frozen) has the times, and what turned out to be wrong or missing in the plan.

The file `results/real_raw.npz` is worked out from the Mulligan evaluation runs (MIT licence, [arXiv 2610.05882](https://arxiv.org/abs/2610.05882)).
