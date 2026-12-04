---
title: 'How a software factory earns automatic approval'
description: 'A review with no findings does not make a change safe to merge. Score the consequences on their own, and test that score against your rollbacks before it approves code.'
publishedAt: 2026-12-04
category: Verification
mark: '◔'
accent: violet
author: guillaume-moigneu
draft: false
---

A code review agent reads a pull request and reports no findings. The diff looks clean. Can the change merge without a human?

More teams ask this question every day. At Meta, lines of code per human-landed diff grew 105.9% in one year, and diffs per developer per month grew 51%. Meta attributes more than 80% of that growth to agents. In the same year, the share of diffs reviewed within 24 hours went down. These numbers come from Meta's [RADAR paper](https://arxiv.org/abs/2605.30208), which describes a system that approves low-risk diffs without a human.

A software factory is a pipeline where agents write, review, and merge code. In a factory, human review is the scarce resource, and automatic approval is the obvious way to save it. A lane is the path that a change follows to merge, such as human review or automatic approval. This article explains how to score the risk of a merge and how to route changes on that score. Then it explains how to prove that the score deserves that trust.

## A clean review answers a different question

A findings review looks for defects: bugs, missing tests, broken conventions. A risk assessment estimates the consequences of a merge. It asks: if something is wrong, what happens after the merge?

The two answers are independent. For example, a one-line change to a shared retry policy can pass every review and still break checkout for every customer. A change with no findings and a large blast radius is still a risky change.

Review tools do not agree on this point. CodeRabbit builds its [merge risk](https://docs.coderabbit.ai/pr-reviews/merge-risk) rating partly from the findings that remain after its review. Sonar's [Gitar](https://www.sonarsource.com/products/gitar/features/risk-triage/) keeps risk separate from the severity of findings, and it rates an uncertain impact as medium.

Upsun Dispatch splits the two questions by time. Its [Issue to code](https://developer.upsun.com/dispatch/docs/workflows/issue-to-code.md) workflow states the risk before any code exists. The plan posted to the issue carries a complexity rating, from trivial to complex, and a list of risks. A team can require approval of that plan before coding starts. After coding, a critic reviews the change. Only fatal findings block the pull request, such as a compile failure or a contradiction with the plan. Dispatch does not compute a merge risk score. Its [human gates](https://upsun.com/dispatch/human-gates/) start closed. Once a workflow proves reliable, a team removes them one at a time. This is the earned approval that this article describes.

In a [talk](https://www.youtube.com/watch?v=u97zh6Rx8to) published on December 3, Itamar Friedman of Qodo makes the same split. He also recommends that a separate session give the risk assessment, not the coding agent that wrote the change.

![A pull request goes through two separate steps. The findings review looks for defects. The risk assessment, in a separate session, asks how bad a mistake is. Both outputs go to the approval policy.](/articles/earn-automatic-approval/two-questions.svg)

## What to score

Score each change on three dimensions. Friedman proposes these three, and they cover the questions that a reviewer asks about consequences.

| Dimension             | Question it answers                                      | Signals that you can measure                                                                                                              |
| --------------------- | -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Blast radius          | How far can a failure spread?                            | Reverse dependencies, affected packages and services, shared configuration, users on the path, other open pull requests in the same area. |
| Behavioral complexity | How hard is the changed behavior to understand and test? | Concurrency, ordering, state, the number of files and subsystems touched, churn in those files.                                           |
| Potential damage      | How bad is a failure, and what does recovery require?    | Payment, authentication, and data paths, the risk of data loss, reversibility.                                                            |

Each dimension has tools that measure part of it. Build graphs give the raw input for blast radius. [Nx affected](https://nx.dev/ci/features/affected), [Bazel](https://bazel.build/query/language) `rdeps`, and [Pants](https://www.pantsbuild.org/stable/docs/using-pants/advanced-target-selection) list the targets that a change reaches. [roam-code](https://github.com/Cranot/roam-code) follows the reverse dependency graph of the code itself with `roam diff`. History signals come from version control. In 2013, Kamei and colleagues grouped them in [five families](https://sailresearch.github.io/sail-website/data/pdfs/TSE_ALarge-ScaleEmpiricalStudyOfJust-in-TimeQualityAssurance.pdf): size, diffusion, purpose, history, and author experience.

Potential damage depends most on reversibility. Jeff Bezos calls an irreversible decision a [one-way door](https://www.sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm) and a reversible one a two-way door. A change behind a [feature flag](https://martinfowler.com/articles/feature-toggles.html) or in a [canary release](https://sre.google/workbook/canarying-releases/) is a two-way door. Its recovery is a switch or a small rollback. A schema migration that drops a column is a one-way door, whatever its size.

None of the three dimensions follows the size of the diff. A ten-line change to the order of two locks is small and hard to reason about. A 400-line rename of a private function is long and easy to follow. The retry policy change is one line, with a high blast radius and high potential damage.

![Three example pull requests rated on the three dimensions. A one-line retry policy change is high, low, high. A ten-line lock ordering change is low, high, medium. A 400-line private rename is low on each one.](/articles/earn-automatic-approval/three-dimensions.svg)

## Score the change against the open work

A pull request does not merge into a frozen codebase. In a factory, agents open many pull requests at the same time, and each merge changes the ground under the others. The risk of a merge depends on the other open work, not only on the diff.

The worst case is a semantic conflict: two changes that merge without a textual conflict and fail together. For example, pull request A renames a configuration key. Pull request B, opened the same day, adds a new reader of the old key. Each one passes its own review and its own tests. The main branch breaks only after both merge.

Add overlap to the blast radius. Compute the blast radius of each open pull request, then count the open pull requests that reach the same area. Shared files are the easy case. Shared reverse dependencies, configuration keys, and database tables are the cases that a diff does not show.

![An illustration of three open pull requests and the modules they reach. Pull request A changes the configuration module and reaches auth and billing. Pull request B changes billing and reaches the configuration module. Their blast radii overlap on billing and configuration. Pull request C changes search and reaches web, with no overlap.](/articles/earn-automatic-approval/open-work.svg)

Overlap also changes how the factory merges:

- Score each open pull request again after every merge that reaches its area. Its context changed, so its old score is stale.
- Test each change on top of the changes ahead of it. GitHub's [merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) groups each pull request with the latest base branch and the pull requests ahead of it. Uber's [SubmitQueue](https://doi.org/10.1145/3302424.3303970) applies the same idea to a monorepo with thousands of commits a day.
- Limit automatic merges per area, not only per source. Two automatic merges in the same area and the same hour are a combined risk.
- Score the complete work package. A feature that ships as five low-risk pull requests can still be one high-risk feature.

Overlap also blurs the outcome data. If several changes land close together, an incident can point at the wrong change. The RADAR authors name this limit. Record the other changes that merged in the same window, so that a later review can separate them.

## Heuristic scores and trained scores

There are two ways to turn signals into a score. A heuristic score combines the signals with fixed weights. A trained score learns the weights from past outcomes.

`roam pr-risk` is a heuristic score. It combines eight factors into a number from 0 to 100. The factors include blast radius, hotspot churn, bus factor, and test coverage. Its own source code describes the blend as heuristic. Most AI review products are a third kind: an LLM reads the diff and gives a rating. None of the products that we looked at publishes the accuracy of that rating against incidents.

Mozilla's [bugbug](https://github.com/mozilla/bugbug) is a trained score in the open. It learns from real regressions, calibrates its probabilities, and logs the regression rate in each risk band. Meta's [Diff Risk Score](https://engineering.fb.com/2025/08/06/developer-tools/diff-risk-score-drs-ai-risk-aware-software-development-meta/) is a fine-tuned Llama model. It predicts the chance that a diff causes a production incident.

Meta also published a direct comparison. In a [2025 study](https://mockus.us/papers/UnfreezeMeta.pdf), a list of risky paths chosen by experts gated 27.3% of diffs and caught 38% of the incidents. At the same gate rate, a model trained on outcomes caught 60.8%. A heuristic score is a good start. A trained score needs outcome data, and the rest of this article explains how to collect it.

## Who made the change

The source of a change is a risk signal of its own. Before any score runs, RADAR sorts each diff by its author: a human, a deterministic codemod, an AI codemod, or an agent runbook. Each source follows its own path.

A deterministic codemod applies a fixed transformation, such as an API rename. RADAR approves the codemod once, and its diffs skip the review of each diff. An AI codemod produces a different diff each time, so each diff goes through the full review. Human authors must meet eligibility rules too, such as their role, an on-call rotation, and a minimum record of changes.

The most useful idea is the track record per source. A RADAR runbook qualifies only after a clean record over 60 days. It needs zero production incidents, a low revert rate, a low rejection rate by humans, and a minimum number of landed diffs. Each runbook also has a daily cap. After an incident, a runbook can go on a denylist.

![An illustration of eligibility per source. Agent runbooks A and B both make lint fixes. A has 30 clean merges in 60 days and is eligible. B has two reverts and is blocked. Runbook C has only five merges and has too little history to qualify.](/articles/earn-automatic-approval/track-record.svg)

Two runbooks can make the same transformation and still get different lanes. Only their history of reverts differs. Automatic approval is not a property of the whole factory. Each source earns it separately.

## Gates in layers

A risk score is one gate among several. A safe automatic lane stacks gates, and a change must pass all of them. RADAR uses six:

1. The source is eligible, from its type and its track record.
2. The change stays out of excluded scope. Some code never merges alone, such as open-source code, SOX-scoped code, and paths on a blocklist.
3. The risk score is below the threshold for that source.
4. An LLM review sorts each change into safe and risky categories. It approves only with a confidence of 8 out of 10 or more. Any risk signal sends the change to a human.
5. The build and the tests pass on top of the changes ahead in the merge queue.
6. The change waits in a landing queue. During the delay, a human can still reject it.

Three rules make the layers safe. A failure at any layer sends the change to a human. An unknown result counts as a failure. The factory can pause automation for a source after an incident.

The score is also a tool for the author. If a change scores high, look for an implementation with less risk, then score it again. For example, put the new behavior behind a flag, or split a migration into reversible steps.

![A change passes six gates in order: source eligibility, scope rules, risk score, findings review, build and tests on top of the merge queue, and a landing delay. If it fails any gate, or if any result is unknown, it goes to human review. Only a change that passes all six merges without a human.](/articles/earn-automatic-approval/layered-gates.svg)

## Thresholds are percentiles, not adjectives

A rating of low, medium, or high says nothing about frequency. Meta's score is a percentile instead. A P5 threshold means that only the safest 5% of diffs pass. Each organization at Meta chooses its own threshold, from its own risk appetite. A heuristic score works the same way. Convert it to a percentile of your own history, and the threshold fixes the share of changes that pass.

Measure a threshold with two numbers. The gate rate is the share of changes that the gate sends to humans. The catch rate is the share of real incidents that fall inside the gated set. The gate rate is a cost, and the catch rate is the protection that you get for that cost. To compare two versions of a score, compare their catch rates at the same gate rate.

Move the threshold in small steps and watch both numbers. RADAR moved its threshold from P25 to P50, and its approval rate rose to 60.31%. The paper reports no statistical test for that change. Use the same order: start strict, collect outcomes, then relax.

## Keep score against your rollbacks

For each merged change, write a record at merge time. Include the source, the version of the assessment, the score, the overlaps, and the lane. Store the record where nobody overwrites it later.

```yaml
change: 4812
source: agent-runbook-lint
merged_at: 2026-11-03
assessment_version: risk-v3
score_percentile: 12
blast_radius: low
complexity: medium
potential_damage: low
open_overlaps: 1
merged_nearby: [4809, 4815]
lane: automatic
rollback_window_days: 7
rollback: none
defect_window_days: 90
defect: open
```

Define trouble before you look at the data. The DORA [change fail rate](https://dora.dev/guides/dora-metrics/) counts deployments that need immediate intervention, such as a rollback or a hotfix. Its newer rework rate counts unplanned deployments that follow an incident. For each change, collect these signals:

- A revert commit for the change.
- A deployment rollback that includes the change.
- A hotfix that names the change or changes the same lines.
- An incident whose review names the change.

Use two windows, because outcomes arrive at different speeds. Rollbacks and reverts usually come within days. Defects come much later. A [2019 study](https://minkull.github.io/publications/CabralICSE2019.pdf) measured the median delay to link a defect to its change at 15 to 416 days, depending on the project. Its authors suggest a wait of about 90 days. Until its window closes, a change is unknown, not clean.

Link each outcome to its cause with explicit references first. For example, a revert names its target, and an incident record names the change. The fallback is the [SZZ algorithm](https://www.st.cs.uni-saarland.de/papers/msr2005/msr2005.pdf), which runs `git blame` on the lines that a fix changed. Its labels are noisy. One [study](https://arxiv.org/abs/1911.08938) found that only about half of the fixes that SZZ identifies are real bug fixes.

Then count escapes. An escape is a change that the score rated safe and that caused trouble. In a factory with an automatic lane, every escape reached production without a human review. The opposite error is a high score on a change that never causes trouble. That error costs reviewer time. Count both, but an escape is the more expensive error.

In a score that works, the trouble rate rises with the score. If the safest group and the riskiest group look the same, the score sorts nothing.

![Two schematic bar charts of the trouble rate by rating, with no real data. On the left, the rate rises from low to high, and the low bar holds the escapes. On the right, all three bars have the same height.](/articles/earn-automatic-approval/outcome-shape.svg)

## Turn each escape into a test case

After an escape, read the assessment that the factory wrote at merge time. Find the dimension that was rated too low. For example, the blast radius was wrong because the assessor did not see a shared dependency. Or the damage was wrong because a database migration was not reversible.

Then change the input of the assessment. Give it a dependency map, or add a rule that an irreversible migration is high damage. Score the old changes again with the new version, and compare the new scores with the known outcomes. This replay is a backtest: old cases, new rules, known answers.

A good change catches the escape and does not push every change to high. If the new version rates everything high, the automatic lane closes, and the score again sorts nothing.

A new rule always catches the escape that it was written for, so that result proves little. Do not use all escapes to write rules. Keep some aside. Then score those escapes with the new version. They show whether the rule catches a type of problem or only one case.

![A loop with seven steps. Score at merge, merge, and wait for both windows. Join with outcomes and find escapes. Change the assessment, backtest it on old pull requests, and score again.](/articles/earn-automatic-approval/feedback-loop.svg)

## Earn the lane per source

You do not need a trained model or Meta's volume to start. A small factory can follow the same order with a heuristic score and its git history. The first phase is shadow mode: you score every change, but you route nothing on the score.

1. Pick a score that you can run today, such as `roam pr-risk` or the rating from your LLM reviewer.
2. Write the merge record for every pull request. Keep every lane on human review.
3. Collect outcomes with a daily job. Reverts are easy to find in the history, as the command after this list shows.
4. For each source, write down the limits for eligibility before you look at the results.
5. After the long window closes, compute the gate rate and the catch rate at a few thresholds.
6. Pick one source that stays inside its limits, such as a runbook for lint fixes.
7. Open its automatic lane with a daily cap and a strict threshold.
8. While the escape count stays under its limit, raise the cap and relax the threshold.
9. If the source causes an incident, pause its lane and return it to shadow mode.

```sh
git log --grep="This reverts commit" --format="%h %ad %s" --date=short
```

This takes months, because the long window alone is about 90 days. Rollbacks are rare, so the counts also stay small for a long time. One or two escapes change a rate a lot, so report the counts next to the rates.

## Traps in the comparison

The tempting comparison is the automatic lane against everything else. RADAR reports it. Its auto-reviewed diffs had a third of the revert rate and a fiftieth of the incident rate of other diffs. The authors say that this is not a causal estimate. The automatic lane takes only changes that already looked safe, so a lower rate is expected.

The useful comparison is like with like. Take the changes that the score rated safe. Compare the ones that humans reviewed in shadow mode with the ones that merged alone. If the escape rate in the automatic lane is not higher, the lane did not cost safety.

Three more effects distort the numbers. First, not every revert is a missed risk. A team can revert a change for a product decision or as a precaution, so tag the reason for each revert. Second, the lane changes behavior. People can pay less attention to a change once a lane exists. Third, review also spreads knowledge. The RADAR authors name this cost, and no revert rate measures it.

## The number that proves little

It is easy to report the share of changes that merge alone. A higher share is a real gain in throughput. But it proves nothing about safety, because a lenient score raises the share and the escape count together.

Report the share next to the two numbers that measure safety: the catch rate of the gate, and the escapes in the automatic lane over time. A factory earns automatic approval with a record: safe ratings that keep holding up against its rollbacks.

A green label is a forecast. Keep the receipts.
