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

Red controls reproduced a confirmed-present companion being reported through ordinary findings and an interrupted metadata request interrupting review. Green controls cover those paths, unavailable evidence, edits versus additions, mixed findings and unrelated summaries. The local suite passed 93 tests, strict mypy, yamllint and actionlint.

In a replay of all 70 original named warnings, the publisher cleared 11 verbatim free-text warnings and retained 59 with a tracked-companion note. It cleared all 70 when expressed through the structured channel. All 70 simulated removals produced the structured warning. These results measure publication behavior on archived inputs. Live model routing into the new channel requires observation after adoption.

A second historical control used a script genuinely added without its companion and a corrective commit on a later PR. Given the identical introducing diff and a structured proposal, the publisher warned on the original head and cleared the warning with the real repaired tree. The source repositories and raw review texts stay in the private audit.

A negative control exposed false missing-companion proposals for names Unity never imports. Five cases failed before restricting the import scope. Controls now cover dot-prefixed paths, tilde suffixes, CVS directories, temporary files and fixture projects outside the import root. See the [Unity hidden-assets documentation](https://docs.unity3d.com/6000.0/Documentation/Manual/SpecialFolders.html).

Independent review caught the root StreamingAssets exception for dot-prefixed files and a copy-header path that skipped the rename-side checks. Both reproduced before the fixes. The final controls keep the StreamingAssets exception, preserve sensitive-file exclusions and filter both sides of quoted copies and renames.
