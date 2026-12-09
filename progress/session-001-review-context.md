# Session 001 · Verify repository facts during review

## Question

Can repository knowledge improve defect detection and prevent unsupported findings? The starting reviewer uses base-revision guides and excludes generated assets, including Unity metadata. An excluded companion may still exist in Git.

## Evidence and task order

1. Establish the pre-change baseline. A retrospective audit identified 70 comments explicitly naming a Unity companion as absent. At each reviewed revision Git contained both the named asset and its companion. These claims occurred on 42 pull requests in four repositories.
2. Check exact-head file presence independently. Required controls cover an existing companion, a removed companion, a companion in the wrong directory, a renamed asset and an unavailable or incomplete lookup. A missing companion and an importer-content defect need separate treatment.
3. Evaluate prompt wording and repository context independently on frozen historical cases. The four arms combine the current or evidence-checking instruction with the current guide selection or targeted context. Reserve later PR families for the holdout. Compare defect detection, unsupported claims, latency and token usage on matched inputs.
4. Consider deployment only for the intervention supported by its controls. Caller adoption uses the existing tested release and immutable SHA pinning process.

## Research

SWE-PRBench found that adding file and repository context could reduce detection across the models it tested. LAURA evaluated retrieval of relevant examples and repository knowledge. These results motivate a paired comparison and an unrelated-context control. CR-Bench motivates matching to the concrete defect, and independently measuring actionable precision.

- [SWE-PRBench](https://arxiv.org/abs/2603.26130)
- [LAURA](https://arxiv.org/abs/2512.01356)
- [CR-Bench](https://arxiv.org/abs/2611.02566)

## Production implementation and controls

The reviewer now queries the reviewed Git commit for Unity asset and companion presence in one bounded metadata request. The publisher requires evidence of absence before accepting a structured proposal for a newly introduced asset. It also checks a narrow set of ordinary absence claims and preserves findings about independent importer and GUID problems.

Red controls reproduced a confirmed-present companion being reported through ordinary findings and an interrupted metadata request interrupting review. Green controls cover those paths, unavailable evidence, edits versus additions, mixed findings and unrelated summaries. At commit `211211c`, the suite passed 93 tests, strict mypy, yamllint and actionlint. [Self Test evidence](https://github.com/Ambiguous-Interactive/review-tools/actions/runs/48247097291).

In a replay of all 70 original named warnings, the publisher cleared 11 verbatim free-text warnings and retained 59 with a tracked-companion note. It cleared all 70 when expressed through the structured channel. All 70 simulated removals produced the structured warning. These results measure publication behavior on archived inputs. Live model routing into the new channel requires observation after adoption.

A second historical control used a script genuinely added without its companion and a corrective commit on a later PR. Given the identical introducing diff and a structured proposal, the publisher warned on the original head and cleared the warning with the real repaired tree. The source repositories and raw review texts stay in the private audit.

A negative control exposed false missing-companion proposals for names Unity never imports. Five cases failed before restricting the import scope. Controls now cover dot-prefixed paths, tilde suffixes, CVS directories, temporary files and fixture projects outside the import root. See the [Unity hidden-assets documentation](https://docs.unity3d.com/6000.0/Documentation/Manual/SpecialFolders.html).

Independent review caught the root StreamingAssets exception for dot-prefixed files and a copy-header path that skipped the rename-side checks. Both reproduced before the fixes. The final controls keep the StreamingAssets exception, preserve sensitive-file exclusions and filter both sides of quoted copies and renames.

## Blinded prompt and context experiment

A paired replay covered 40 held-out PR families in eight repositories. Each of four configurations received the same revision and code excerpt. The study also ran a development-only control using unrelated context of the same token length. A local, pinned 27B model completed 253 of 286 requests. The remaining 33 reached the output cap. The deployed review model has yet to be measured.

Code-level adjudication ruled out one of 24 historical target allegations. With all 23 verified targets counted, including incomplete responses as misses, current instructions and guides found 2, the evidence-checking prompt found 1, targeted repository context found 1, and the combination found 2. Of 16 verified major targets, those configurations found 2, 1, 1 and 1 respectively. Independent assistant regrading agreed on all 20 sampled finding labels.

On the 48 revisions across 36 families where both the current and combined configurations completed, the combination produced 0.61 fewer contradicted findings per family (95% family-bootstrap interval 0.36–0.89 fewer). The paired major-detection difference was zero percentage points (interval −27.3 to +27.3). None of the candidates met the preregistered criterion for deployed-model confirmation. Retain the current shared instructions and guides.

The extra context supplied the complete deciding fact for none of the 24 holdout labels. Thirteen passages contained partial evidence. A fresh retrieval experiment should measure whether it returns the relevant caller, consumer, lifecycle test or versioned dependency contract before running the reviewer. Separate executable controls verified a serialized field and a dependency conversion against the historical Rust lockfiles. A language control confirmed different behavior in checksum-pinned Lua 5.4 and 5.5 interpreters.

The Unity verifier is ready for release review. After the import-scope and copy-path fixes, commit `1c8659b` passed all 106 tests, strict mypy, yamllint and actionlint. [Self Test evidence](https://github.com/Ambiguous-Interactive/review-tools/actions/runs/48251508093). After caller adoption, measure structured proposals, suppressed false warnings, surviving free-text claims and unavailable lookups.
