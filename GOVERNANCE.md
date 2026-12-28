# Governance

Small project, written-down rules. The point of writing them down is that anyone can hold the
maintainer to them.

## Who decides

| Decision | Who | How it is recorded |
|---|---|---|
| Add or remove a listing | any maintainer, one approval | the merge commit and the linked issue |
| Change the schema, taxonomy or workflow | owner (`@Zer-0ne`), after a public issue | the issue and the `DECISIONS.md` entry |
| Add a maintainer | owner | `GOVERNANCE.md` + `.github/CODEOWNERS` in the same PR |
| Licence change | owner, with a note in `CHANGELOG.md` | the commit |
| Take the repository public | owner only, explicitly | `DECISIONS.md` |
| Publish the dataset/MCP server elsewhere | owner only, explicitly | `DECISIONS.md` |

Until there is a second maintainer, `@Zer-0ne` is the reviewer of record and the appeal reviewer. That is
a conflict of interest when the listing is one of their own products; it is handled by disclosure, not
by pretending otherwise — see below.

## Conflicts of interest

- Affiliated submissions must set `maintainer_affiliation: true`, which puts a disclosure on the page.
- A maintainer may not be the sole reviewer of a listing they are affiliated with. If there is no second
  maintainer, the listing is merged with the disclosure visible and the reason stated in the PR body.
- No paid placement, no sponsored ordering, no "featured" position. Alphabetical order everywhere except
  collections and comparisons, which state their criterion in the file.

## Removal and appeal

1. Removal happens when: the tool is gone, the policy is violated, or the owner asks.
2. The reason is written in the merge commit; the `CHANGELOG.md` records the change.
3. Appeals: open an issue titled `Appeal: <id>` with a source. A reviewer who did not make the original
   decision decides within 14 days. With only one maintainer, the appeal and the decision stay public in
   the issue so a future maintainer can revisit it.
4. `id` is never reused.

## Maintainer expectations

- First response to a submission within 72 hours; decision within 7 days. If that is not possible, the
  issue gets a comment saying when.
- Never merge a listing you have not read. The validator catches schema errors, not wrong facts.
- Never demand a backlink, star, payment or reciprocal listing.
- Do not use the repository's name or the editor's position to promote an affiliated product beyond the
  disclosure.

## Transparency

- Every listing's sources and check date are public in the data.
- Every removal is in git history and in `CHANGELOG.md`.
- Metrics targets are in `analytics/` and marked as targets, not results.
- Research method and its limits are in `docs/METHODOLOGY.md`.

## Licence of contributions

By opening a pull request you agree that your contribution to the catalogue data is licensed
[CC0-1.0](DATA_LICENSE) and your code contribution is licensed [MIT](LICENSE). No CLA, no copyright
assignment.
