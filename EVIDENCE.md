# What was found: Same start, different actions

## Update, 31 December 2026: searched again before the test

*Corrected on 1 January 2027, after the independent check: Fork-JEPA, Mulligan, PAIRS, TwinTrial (which numbers are our own), the chance level of repeated runs, and one paper that was missing.*

Five AI agents searched and a sixth tried to prove them wrong. arxiv.org could not be opened from here, so papers were read as text copies on huggingface.co, as project pages or code, or only as search summaries. The last column says which.

**Has anyone done it? In simulation, partly. The gap is much smaller than on 28 December.** We found nobody who compares same-start recordings with new-start recordings at the same number, with the same kind of actions and the same training. That is not proof that nobody has. Several of the closest papers could not be opened in full.

| Work | What it did | What it leaves open | How it was read |
|---|---|---|---|
| [Fork-JEPA](https://arxiv.org/abs/2611.28350), November 2026 | Goes back to a saved simulator state, runs two actions and trains a small JEPA world model on the difference. 1,024 such pairs raised planning success from 35% to 48%. 60% more ordinary recordings gave 38% | The ordinary recordings show only one action per start, and the page doesn't say how varied they were. So "same start" may be mixed up with "more varied actions". The numbers were very unequal. Trained the ordinary way, the same pairs gave 42%. All this is one made-up world with hidden zones. There another training step without any new recordings gave 61% on its own, and both together 68%. In its pushing world that step alone made things worse (92% to 82%), and both together gained only 2 points (92% to 94%). In two other worlds both together gained 14 (86% to 100% and 66% to 80%) | Project page |
| [Do-JEPA](https://arxiv.org/abs/2609.37378), September 2026 | The same core idea | Its control uses the same recordings, so it tests the training, not how to record | Search summary |
| [CureWM](https://huggingface.co/papers/2610.09134.md), October 2026 | The only equal count we found for a world model: 140 failures from altered replays against 140 ordinary failures, in simulation. Score gap 0.124 against 0.014 | Both sides also shared 580 same-start successes, and the test was made of altered replays | Full copy |
| [Mulligan](https://huggingface.co/papers/2610.05882.md), October 2026 | On a real robot, people showed the task again from the start where the robot had failed. At equal numbers of runs this gave 38% against 14% on the marker task after round one, and 47% against 48% after round two. On the nut task it was 34% against 28%, then 54% against 40%, and about equal after that | It trains a robot program, not a world model | Full copy |
| [PAIRS](https://huggingface.co/papers/2612.06903.md), December 2026 | Rankings from the same start gave 55.8% success, rankings from other starts 54.2%. Both used the same recordings, only the rankings were paired differently. Training the model on such runs with a paired loss gave nothing (42.4% against 42.6%) | It adapts a frozen model | Full copy |
| [Counterfactual World Models](https://arxiv.org/abs/2611.24778), November 2026 | Proves that ordinary recordings alone can't say what another action would have done in the same moment. Its way out needs no second recording: take the error just seen and add it to the forecast for the other action. That is the same trick as our "second try" | It doesn't compare ways of recording | Full copy |
| [LIBERO-CF64k](https://huggingface.co/datasets/OpenWAM-Stanford/LIBERO-CF64k) | 64,000 open simulated pieces with several actions per start | No group with new starts of equal size | Data card |

**The strongest rivals need no reset**
- **Varied actions from new starts.** [A2-JEPA](https://arxiv.org/abs/2612.28528) adds random noise to the robot's moves while recording. That alone raised success on new goals from 23.9% to 45.4%. With a loss that makes the model guess the action back it was 71.9%. That loss alone did nothing.
- **[AFFECT](https://huggingface.co/papers/2611.25980.md)** makes real-robot models listen to actions, "without requiring repeated executions from the same initial state".
- **The same object, never put back.** Our own small calculation says this keeps most of the benefit if what is hidden belongs to the object.

**What old statistics says.** Trying several treatments on the same patient helps if patients differ in ways nobody can see. Then the difference between two treatments is cleaner. But each new patient also teaches something new, so for the average result new patients are better. For a world model this means: same starts could help to tell two actions apart, above all with few recordings, and should be worse at saying where things end up.

**How exact is a real reset?** We measured it ourselves in 24 real runs of TwinTrial. The object that was put back by hand stood a median of 7 to 12 mm from where it stood in another run of the same session, about 4 to 7 mm in each direction.

**Real recordings that fit.** The [Mulligan evaluation runs](https://huggingface.co/datasets/mulligan/real-marker-d2-r05-eval) (MIT licence, no account needed) have 2,850 real runs from 800 recorded starts, with 2 to 15 different runs from each. Real runs are noisy: the same start and the same program gave the same outcome in only 62% of 150 pairs, where chance alone gives 52 to 62%. CureWM's real runs are not public. MIT's set with 100 repeats of each push would fit best, but its site can't be reached from here.

**Corrections to what stands below**
- "Repeated real trials agreed only 71% of the time" was about AI programs that choose their own moves, not about one fixed action. In the same data, by our own count, runs from *different* starts agreed 70% of the time.
- OrchardWorld-Sim's gain came with 2.2 times as many recordings.
- WorldReforge's 43.3% is against the untouched model. Against the same recordings without its extra losses it is 3.9%.
- WorldSync's numbers differ between versions of the paper. The copy we read has 0.0258 to 0.0170 for the paired loss, and one real task.

---

*Below: the first search, 28 December 2026, unchanged.*

From the sweep on 28 December 2026. AI agents did the searching and judging, and nobody was interviewed. Only a few of these sources were reopened by hand, so check one before you quote it.

**Verdict:** Research question, not a business, 2 out of 5. How sure: medium.

## The version worth testing
A small private test set of real liquids, cloth and soft objects. Each scene is rebuilt from one measured start, a few planned actions are run from it, and each action is repeated enough times to report the spread of results, so a robot world-model team can check whether predictions change correctly when only the action changes.

## Closest company or paper
Closest paper: CureWM (https://arxiv.org/abs/2610.09134). It altered the actions of successful robot runs, replayed them on a real arm, recorded what happened and retrained a released world model on the results. The real part is small: 40 cup demonstrations and 140 altered replays, two rigid objects, one robot. It has no liquids or cloth and is not a product. Closest company: Roborax (https://www.roborax.ai/blog/deformable-object-manipulation-data/). It advertises standard starting states for cloth and other hard objects, and elsewhere recommends scripted poor actions for world-model data. I did not see it join the two into one offer of many actions from one start, but nothing obvious would stop it.

## Who might pay
No buyer was found. The most likely kind is a team training robot world models that take actions as input. The evidence points to them doing it themselves: PsiBot says it adds about 30% failure runs, some collected on purpose, and a write-up on the Physis model says its team builds its own paired samples by changing the action. A robot testing or data company could add this as one more job type.

## Biggest risk
Teams that want this can make it themselves in a small batch, or restart a simulator exactly for almost nothing. CureWM's real cup task needed only 140 altered replays. At Positronic's list price of $12 per two-minute run that is about $1,680 before setup, which looks like a one-off job, not a business. Positronic's guide does not clearly say it accepts a fixed list of actions.

## The judge's reasons
The three skeptics each wounded the idea and none killed it. I agree, and lower promise from 3 to 2.

THE NEED IS REAL, AND A LITTLE STRONGER THAN THE SKEPTICS SAID. I found one source they missed. An AMD article from October 2026 tested one simulated bottle task. Training on ordinary failures cut false successes from 82.5% to 26%. But when the result depended on action details from a shared start, the model still drew 29% to 40% of failures as successes, even for failures it had trained on. Adding more of the robot's own runs did not fix this. The author names same-start pairs as a direction to test. This is one task in a simulator, and the author cannot tell whether the model failed to learn the difference or simply drifted over time.

THE BEST PROOF IS WEAKER THAN IT LOOKS. CureWM's 0.124 against 0.014 result is simulated. Its test set was also made of altered replays, the same kind of data as the winning training set, so that side had a home advantage. On the real arm, the authors say training-data counts were unequal and samples small. They also say better prediction did not establish better robot control.

THE SIMPLE FIXES ARE GOOD BUT NOT PROVEN ENOUGH.
- RoboWorld100 found that human play beat task-only recordings: 63.3% real success against 33.3%. It never compared play with same-start data.
- WorldReforge cut error in predicting how two actions' results differ by 43.3% using only simulated runs, but its gain on real failure videos was small (0.68 dB).
- In a simulated apple-picking study, adding same-start data raised correct ordering of two actions only from 73.5% to 75.1% for success, and from 72.9% to 77.3% for contact.
- I found no test on real liquids or cloth that compares these routes at equal cost. That is the open question.

NOVELTY IS THIN. MIT's public pushing data already repeats each push 100 times across many angles and contact points, though it records positions, not camera film. CureWM did the world-model version on a real arm. What I did not find is a filmed real set for liquids and cloth with repeats and hidden results. Deform360, a large 2026 set of soft-object recordings, showed no sign of repeated starts in a text search.

NO BUYER. My three searches, one in Chinese, found no supplier, contract or request for this. That is why it is research_only and not worth_testing. A paid order or a public request from a world-model team would change my mind.

LIMITS. I used three searches. I read papers by targeted text search, not line by line. I contacted nobody, so private deals would be invisible to me. TwinTrial's 71.4% agreement between repeated real trials has a wide range (55.6 to 86.5), so the number of repeats needed is uncertain.

## The three attacks
### It isn't new: wounds it

The method is not new. What was not found is a finished product selling it.

1. The full design was done on a real robot about ten years ago. MIT's push dataset (paper 2016) uses a robot that drags the object back to roughly the plate centre, measures its position, then pushes with a planned grid of contact points, angles, speeds and accelerations. That gives about 6,000 pushes per object and surface. A follow-up public set repeats every push 100 times across 31 angles and 11 contact points, about 34,000 pushes by my arithmetic. One further push was repeated 2,000 times. This covers most of what the entry calls missing: a large public dataset, one measured start, a planned spread of actions, and enough repeats to average out chance. Limits: it holds positions and forces, not camera film. It covers one simple hard-object task and has no private portion. The start is matched relative to the object, not to an exact spot on the table.

2. The world-model version was done on a real arm in October 2026. CureWM turned 40 real cup demonstrations into 140 physically run altered replays from shared starting scenes (107 failed, 33 succeeded). It retrained a released world model on them, and the abstract links its code. This is the idea itself, at small scale.

3. A world-model builder says it already does this in-house. The Physis team's write-up, hosted by the Beijing Academy of Artificial Intelligence, says it changes the action under controlled conditions to build counterfactual paired samples covering views, object states and outcomes. Its sources mix simulation and real robots, and it does not say how many pairs are real.

4. A supplier has published both halves. Roborax's August 2026 article on world-model data says programmes wanting such data add scripted sub-optimal actions and random perturbations. Its November 2026 article on cloth and liquids says to use standard starting states with a repeatable procedure for each. It also says its own teams work with standard initial states and logged conditions on every episode. The two are not joined into one 'same start, many actions' product, but nothing technical was seen that would stop Roborax.

5. A self-serve route partly exists. Positronic lets an organisation reuse a scene number so that later orders lay out the recorded table again, runs the robot from the customer's own server, and returns recordings. Its guide does not confirm that fixed, scripted actions are allowed.

Why this is not a kill: I found no company selling this as a named product, and no large filmed public set with many actions per start, repeats and hidden results. The nearest real-cloth work, a 2022 garment-flinging paper, tried many fling settings with three repeats per action in some methods. Its authors say the garment is not in an identical state after each reset, and it was built to learn a fling, not to supply world-model data.

### A simpler fix works: wounds it

World models do need to see varied actions and failures. No paper I opened shows they need REAL recordings that return to one start, and several cheaper fixes already give real-robot gains without them.

1. ORDINARY VARIED PLAY, NO RETURN TO ONE START.
- RoboWorld100 (Dec 2026) compared human play with task-only recordings at the same training budget. The average gap to real-robot success fell from 40 to 15 points. On pouring balls it fell from 80 to 30. Policies improved inside the play-trained model reached 63.3% real success, against 33.3% with the task-only model.
- Interactive World Simulator used about 600 play episodes per task, roughly six hours for one person. It reports strong agreement with real results on rope routing, pile sweeping, mug grasping and T pushing.
- PlayWorld let a robot play unattended with objects including a towel. Its predicted success rates correlated 0.88 with real ones.
- DreamPlan trained on 2,056 automatically collected, mostly failed or poor attempts on cloth, rope and soft toys, and called that data 'surprisingly sufficient'.

2. CHANGE THE TRAINING, NOT THE DATA.
- AD-WM, a JEPA-style model, targets exactly this fault: telling apart different actions from one state. With the same DROID robot data as its baseline, it raised real pick-and-place success from 42.2% to 71.1%.
- Another paper makes same-first-frame pairs for free by pausing, retiming or reversing existing video.
- DreamTrue cut judged defects from 48.12% to 6.25% with no new robot recordings.

3. DO THE RESTARTS IN A SIMULATOR.
- WorldReforge trained only on simulated altered grasps. It cut error in predicting the difference between two actions' outcomes by 43.3% (tested in simulation) and modestly improved image accuracy on real failure videos.
- WorldSync combined simulated varied actions with a small set of ordinary real demonstrations. It beat the comparison model on all four real-robot tasks by 12 to 24 points.
- For soft objects, a simulator fitted to video of the object matched real success rates with correlation above 0.9 on plush toy, rope and T-block tasks.

4. THE EXTRA VALUE OF SAME-START DATA CAN BE SMALL.
- In OrchardWorld-Sim, a model trained on one random action per state already ordered same-state action pairs correctly 73.5% of the time. Adding same-start data raised this only to 75.1% for success, and from 72.9% to 77.3% for branch contact.
- In WorldSync's step-by-step data test, altered replays gave the smallest gain and ordinary policy runs the largest. The authors warn that the order of adding data affects this.

5. A TEAM CAN DO IT ITSELF. CureWM's whole real cup dataset was 40 scripted demonstrations plus 140 altered replays. At Positronic's list price of $12 per two-minute real run, 140 runs is about $1,680 (my arithmetic). That looks like a small script, not a supplier's market. Exact real restarts are also not possible: TwinTrial says no reset reproduces the same start, and its repeated trials agreed only 71% of the time.

WHY THIS DOES NOT KILL IT.
- The only matched test I found between altered replays and ordinary policy failures favours altered replays, 0.124 against 0.014 (CureWM, in simulation). The authors say the shared start is not established as the sole cause.
- In pico-WAM, also simulated, branching data raised task coverage from 43.8% to 78.4% against demonstrations alone.
- PlayWorld found human play gave the worst policy evaluation, which conflicts with RoboWorld100, so 'just collect play' is not always safe.
- No paper I opened compares real same-start data with real play at equal cost.
- I found no simulator or play result shown to predict real liquid spills.

### Nobody would pay: wounds it

Nobody was found buying this. The likely buyers can order something close to it themselves, are doing it in-house, or are using free or simulated substitutes. That is strong evidence against a stand-alone company. It is not proof that nobody would pay, because robot data in general does sell.

WHO WOULD BUY: teams training world models that take robot actions as input. My searches and the input file turned up about 10 to 15 by name: NVIDIA, Runway, 1X, Dyna, Rhoda, PsiBot, AgiBot, Physis, One Robot, World Labs, AMI Labs and a few others. My guess at the worldwide total is 20 to 40; that is not a sourced count. As a rough comparison, XDOF reports about 20 active customers and Maxinsights more than 30, each across all of its data.

WHY THEY WOULD NOT PAY A SPECIALIST:
1. They can nearly order it already. Positronic lists $12 for a two-minute run on a real robot arm. Its guide lets a customer connect a model on the customer's own server, name a scene seed so later orders lay out the same recorded scene, choose the arm's start pose, and download every run. CureWM's main real-robot task used 40 demonstrations and 140 altered replays. At that list price, 180 runs would cost about $2,160 (my arithmetic). Limits: the scene is laid out by hand, custom tasks are by arrangement, and the guide does not say outright that a fixed list of actions is accepted.
2. The proven need is small. One research team fixed a cup task with those 140 replays on its own arm. That looks like a small one-off job, not a repeat purchase.
3. Those who believe in it do it themselves. PsiBot says its world model needs failed and alternative outcomes. It adds about 30% failure runs, either collected on purpose or left over from normal work. Physis's founder says its rare break-and-spill data comes from a data production loop it built itself, using simulation. Runway advertised a $270,000 to $370,000 engineer to design data collection on its existing robot setup. OpenAI had about 100 data collectors in its own lab, then disbanded its stand-alone robotics team in November 2026, saying general models can be applied directly to robots.
4. A free substitute hits the same target. WorldReforge altered grasps in simulation to make 62,000 runs, trained only on those, and cut the error in predicting how two actions' outcomes differ by 43.3%. It also reports better reconstruction of real failure videos. Its abstract says code, data and models are available. DreamTrue and Dream2Fix generate the alternative outcomes with a world model instead of recording them.
5. Spending is going elsewhere. NVIDIA's GR00T 2 used about 92% human video and 5% robot teleoperation by hours. 1X adapted its world model with 70 hours of robot data. Runway's robot fine-tune used only successful runs from a public dataset, about 277 hours. A Genesis AI co-founder, whose company uses Maxinsights data, said controlled datasets alone are not enough.
6. A buyer cannot yet show a payoff. CureWM's authors say better prediction did not establish better robot control, and their hardware evidence covers two objects on one robot. TwinTrial found repeated real trials from one fixed arrangement agreed only 71% of the time, so each action needs several repeats, which raises the price.

WHAT CUTS AGAINST MY SIDE: robot data does sell. XDOF raised $70 million, Maxinsights says it is the largest data provider behind Dyna's world-action model, and Aktoria claims six-figure contracted revenue each week (not independently verified). PsiBot collecting failures on purpose shows the need is real. I found no company that tried to sell this exact product and failed. Eidon AI, which collected household video for robot training, did shut down in 2026, but the part of the article I could read gave no reason, so it proves little.


## Sources
- https://www.amd.com/en/developer/resources/technical-articles/2026/rl-inside-world-models.html: October 2026, one simulated task: training on ordinary failures cut false successes from 82.5% to 26%, but failures decided by action details from a shared start were still drawn as successes 29% to 40% of the time, and more of the robot's own runs did not fix it. Names same-start pairs as a direction to test.
- https://arxiv.org/html/2610.09134: CureWM: 40 real cup demonstrations and 140 altered replays (107 failed, 33 succeeded). The 0.124 against 0.014 comparison is simulated and scored on 484 held-out altered replays. Authors say shared starts are not established as the sole cause, hardware covers two objects on one robot with unequal training-data counts, and better control is not established.
- https://arxiv.org/html/2612.11069: RoboWorld100: human play beats task-only data, with the gap to real success falling from 40 to 15 points and real success of 63.3% against 33.3%. It does not compare with same-start data, and says its metrics do not directly assess contact and deformation.
- https://arxiv.org/html/2611.33925: WorldReforge: trained on 62,000 simulated runs, it predicts the difference between two actions' results with 43.3% lower error than the untouched model. The gain on real failure videos is only 0.68 dB.
- https://arxiv.org/html/2612.08044: OrchardWorld-Sim, simulation only: adding same-start data raised correct ordering of two actions from 0.735 to 0.751 for success and from 0.729 to 0.773 for branch contact.
- https://arxiv.org/html/2612.26425: TwinTrial: says no reset reproduces the same start twice; repeated real trials from fixed arrangements agreed 71.4% of the time, with an interval of 55.6 to 86.5.
- https://web.mit.edu/mcube/push-dataset/: Public real pushing data with 100 repeats of each push across contact angles from -1.5 to +1.5 radians and 11 contact points. It records positions of the pusher and the object.
- https://www.roborax.ai/blog/world-models-robotics-data/: Roborax says programmes wanting world-model data add scripted poor actions, random changes and recoveries. The passages read do not mention returning to one start.
- https://www.roborax.ai/blog/deformable-object-manipulation-data/: Roborax advises standard, repeatable starting states for cloth and says its own teams use standard initial states and logged conditions on every episode.
- https://www.roborax.ai/blog/robot-policy-evaluation-protocol/: Roborax offers scripted real-robot trials with logged conditions, and advises resetting scenes with marked poses, templates or reference photos.
- https://raw.githubusercontent.com/Positronic-Robotics/positronic/main/client/README.md: A scene seed makes an organisation's later orders lay out the recorded scene again, a customer can connect its own server, and episodes can be downloaded. I saw no clear statement that a fixed action list is accepted.
- https://positronic.ro/pricing: List price of $12 for a two-minute real-robot run, with custom evaluations by arrangement.
- https://www.psibot.ai/en/from-human-skill-to-robotic-mastery-en/: PsiBot adds about 30% failure runs, collected on purpose or left over from normal work, so its world model can handle alternative outcomes.
- https://hub.baai.ac.cn/view/60103: Chinese write-up on the Physis model: the team changes the action under controllable conditions to build paired samples of what would have happened. I did not see the real share stated.
- https://arxiv.org/html/2611.30120: AxE Bench: 981 original and variant pairs, 414 of them changing the action, but a pair that changes several things is counted under each, so the number changing only the action stays unknown.
- https://arxiv.org/abs/2607.05390: Deform360: 198 everyday objects, 1,980 interaction sequences and over 215 hours of recordings for soft-object world models. A text search of the full paper found no mention of resets, repeats or liquids.
- https://arxiv.org/pdf/1604.04038: MIT 2016 paper: the robot drags the object back to about the plate centre if needed, about 6,000 pushes per object and surface, and one push repeated 2,000 times. Even careful attempts to repeat the same start gave noticeably different outcomes.
- https://huggingface.co/datasets/lindaxu525/AxEBench: AxE Bench card: pairs are labelled by whether only the agent side, only the environment side or both changed. 414 pairs change the action, but one pair can count under several factors. Only 44 recordings and 34 pairs are public so far, for non-commercial use.
- https://arxiv.org/abs/2206.08921: Berkeley 2022: one robot arm tries different fling settings on 36 real garments, with a reset each cycle and three repeats per action in some of the methods. The paper says the garment is not in an identical state after each reset.
- https://arxiv.org/abs/2612.11911: RoboKata, 7 December 2026: 3,000 episodes in 500 groups, each with six runs from the same scene and robot state but a different object, grasp or route, used to train a world-action model. The benchmark is built in simulation, so this is not real-recording prior art.
- https://arxiv.org/abs/2609.27275: BranchDrive, September 2026: 606 driving starts, each with one normal and twelve altered futures. It is made in the CARLA simulator, not from real driving.
- https://arxiv.org/abs/2607.26452: CG-World, July 2026: computer-graphics data that includes 5,000 action branches from held-fixed conditions, including changes of grasp, speed, tilt and release. The authors say it is not equal to real-world ground truth.
- https://arxiv.org/html/2605.27589: What-If World, May 2026: 319 pairs of 'what if' prompts from one real frame, scored by rubric. Only the starting frame is real; no filmed alternative outcomes were seen in the parts read.
- https://jobs.madrona.com/companies/runway-3/jobs/81324241-member-of-technical-staff-robotics-engineer: Runway advert: the role designs robot data collection protocols for its world models and runs controlled experiments linking data make-up to physical success, using existing lab equipment. It does not mention same-start recordings.
- https://arxiv.org/html/2603.08546: Interactive World Simulator: about 600 real play episodes per task, around six hours for one person, gives strong positive correlation with real policy results on T pushing, rope routing, mug grasping and pile sweeping. I did not find a single correlation number in the text.
- https://arxiv.org/html/2603.09030: PlayWorld: unattended robot play, including a towel, gives a 0.8766 correlation between predicted and real success. Against my side, human play gave the worst policy evaluation in the same paper.
- https://arxiv.org/html/2603.16860: DreamPlan: 2,056 automatically collected, mostly poor attempts on cloth, rope and soft toys were enough to train a useful action-driven video model; real task gains of 15 to 40 points with ten trials per task.
- https://arxiv.org/html/2609.30264: AD-WM: a training change, with a frozen V-JEPA 2 encoder and matched DROID data, raises real pick-and-place success from 42.2% to 71.1% (45 trials per model). It targets comparison of different actions from the same state without new recordings.
- https://arxiv.org/html/2611.30898: World Models as Native Latent Action Models: builds pairs sharing a first frame by pausing, retiming or reversing the same source video, and shows an example where this stops the model ignoring the action signal. It changes robot motion timing, not new physical outcomes.
- https://arxiv.org/html/2610.12468: DreamTrue: alters recorded actions, scores generated outcomes with a reward model trained on human-marked defects, and cuts the defect rate from 48.12% to 6.25% with no additional real-robot data collection.
- https://arxiv.org/html/2608.24885: WorldSync: varied simulated actions plus a small set of real demonstrations beat the expert-trained comparison model on four real tasks by 12 to 24 points. Altered replays gave the smallest step in its data test and policy runs the largest. Its paired-action loss did help (error 0.0264 to 0.0214), so pairs are useful. The paper lists only ordinary demonstrations as real data; that the pairs are simulated is my reading, not an explicit statement.
- https://arxiv.org/html/2511.04665: A soft-body simulator fitted to object video matches real policy success with correlation above 0.9 on plush toy packing, rope routing and T-block pushing. The ordinary IsaacLab simulator was poor: 0.237 on rope, and it could not stably simulate the plush toy. No cloth or liquid result was seen.
- https://arxiv.org/html/2611.01039: pico-WAM: against my side, simulated branching data raises coverage from 43.8% to 78.4% over demonstrations only at matched updates. It also says branching needs replay from arbitrary states and 'is not a hardware collection procedure'. In a second task, plain noisy runs also improved ranking.
- https://arxiv.org/abs/2611.33925: WorldReforge: 62,000 simulated runs made by altering grasps. Training only on simulation cut the error in predicting how two actions' outcomes diverge by 43.3% and improved reconstruction of real failure videos. The abstract says code, data and models are available.
- https://arxiv.org/abs/2610.12468: DreamTrue alters recorded actions and generates the outcomes without paired real recordings, cutting human-judged interaction defects from 48.12% to 6.25%.
- https://arxiv.org/abs/2603.13528: Dream2Fix generates alternative failure runs from successful real demonstrations inside a world model, producing over 120,000 paired samples. It calls real-world failure collection costly and unsafe.
- https://eu.36kr.com/en/p/3826129009234824: Physis's founder says rare break-and-spill data is made in a self-built production loop using simulation. He also says partner companies supply real-machine data and that the firm is not in a hurry to commercialise.
- https://arxiv.org/html/2612.04352: Runway's Praxis-1 used public robot datasets including DROID and ABC-130K among its robot data. Its DROID fine-tune used successful episodes only, about 277 hours.
- https://1x.tech/discover/world-model-self-learning: 1X trained its world model on 900 hours of first-person human video, then 70 hours of robot data. A companion model used 400 hours of unfiltered robot data including random play.
- https://read.corematter.com/p/corl-2026-recap: Conference recap: Chinese teleoperation data at $70 to $141 an hour, simulated robot data at an estimated $2 to $5 an hour, GR00T 2 trained on about 92% human video and 5% teleoperation by hours, and a robotics founder calling bought teleoperation commoditised.
- https://siliconangle.com/2026/06/17/robotic-teleoperation-data-startup-xdof-launches-70m-funding/: Against my side: XDOF raised $70 million and reports about 20 active customers including frontier AI labs. It also released a free dataset of 130,000 robot runs.
- https://roboticsandautomationnews.com/2026/10/28/maxinsights-raises-30-million-to-build-training-data-platform-for-physical-ai/106432/: Against my side: Maxinsights claims more than 30 customers and says it is the largest data provider behind Dyna's world-action model. It sells recordings of everyday human activity. A Genesis AI co-founder says carefully controlled datasets alone are not enough.
- https://roboticsandautomationnews.com/2026/12/16/aktoria-robotics-6-million-seed-real-world-data/108772/: Aktoria sells robot recordings including moments when an operator takes over, and claims six-figure contracted revenue each week. The article says this is unverified and that no customers were named.
- https://www.businessinsider.jp/article/open-ai-robotics-lab-humanoid-robots-2026-1/: OpenAI had about 100 data collectors, on contract, operating robot arms in its own San Francisco lab, with a second lab planned in Richmond.
- https://fortune.com/2026/11/13/openai-disbands-robotics-team-as-its-general-models-start-running-robots/: OpenAI confirmed it disbanded its stand-alone robotics team, saying general-purpose models can be applied directly to robotics. It says robotics remains a long-term priority.
- https://www.roboticscenter.ai/blog/robot-data-collection-cost: A vendor's own guide puts robot recordings at $8 to $35 each and a production dataset of 500 or more demonstrations at $50,000 to $200,000, with outsourced work from $2,500.
- https://www.ycombinator.com/companies/one-robot: One Robot (YC Winter 2026) builds world-model simulations for textiles and box folding from task data, pitched as reducing dependence on real-world collection.
- https://runtimewire.com/article/eidon-ai-shuts-down-open-sources-robot-training-video: Eidon AI shut down in 2026 and gave away 1,274 hours of household video for robot training. The readable part of the page gave no reason.
