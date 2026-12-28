# Draft: Hacker News (regular submission, NOT Show HN)

**Why not Show HN:** the Show HN guidelines say the post is "for something you've made that other people can
play with" and explicitly exclude newsletters and curated lists. A directory is a list. Submitting it as
Show HN would be off-topic on HN's own terms.

**Title options (pick one, write it yourself):**

1. `A tool directory where every listing is one JSON file with a verification date`
2. `What 9,000 open pull requests say about awesome lists`
3. `I checked whether "verified" meant anything in tool directories`

**URL:** the repository, or the blog post if one exists first.

**First comment (write in your own words, HN readers notice generated text):**

> Context on the numbers: I pulled stars, contributor counts and open/merged PR counts for about 25
> directories from the GitHub API. The pattern that stood out was review throughput, not popularity —
> the biggest MCP list has more open PRs than merged ones in its whole history.
>
> The design response is one JSON file per entry, JSON Schema validation, and generated README/JSON/CSV/HTML.
> "Verified" means a maintainer read the sources on the date in the field; anything else says
> "maintainer-submitted". Unknown is `null`, not `false`.
>
> Happy to answer questions about the data model or the validator — especially if you think a rule is wrong.

**Before posting:** check the submission is not a duplicate, do not ask anyone to upvote, and be around
for a few hours to reply. If the thread goes badly, that is information, not a failure.
