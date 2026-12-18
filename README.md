# Anti-SLAPP Watch

Track new Canadian anti-SLAPP reasons and published appeal dispositions. The starter profile focuses on Ontario and the Supreme Court of Canada. Each alert includes the decision, the procedural result, why it matters, and a source excerpt if the reasons are available.

## Start here

Install Python 3.9 or newer and the [Codex CLI](https://developers.openai.com/codex/cli/). Run `codex login` once. Set `CODEX_BIN` to the executable's full path if your shell cannot find it.

From this repository’s folder, run a preview:

```sh
python3 watch.py --preview
```

Run `python3 watch.py` to save alerts to `private/latest.md` and start tracking what you have seen. Older alerts are kept in `private/digests/`. On macOS, use `open private` to find them.

## Receive daily alerts

```sh
python3 schedule.py enable
python3 schedule.py status
```

This runs daily at 8 a.m. local time for the signed-in macOS user and displays a system notification when the digest has new findings. Use `--hour 9 --minute 30` with `enable` to change the time. Use `disable` to stop it. The scheduler copies the runner to Application Support so macOS can run it in the background. The `private/` link keeps reports and the private profile accessible from the checkout. Re-run `enable` after a code update. Daily scans require a working Codex login, internet and a logged-in Mac. If a report does not arrive, check `private/schedule-error.log`. On Linux, schedule `watch.py` with cron and read the Markdown digest. Codex scans use your account’s model usage allowance.

## Sources and coverage

The default uses public web search. Add a CanLII query RSS feed to your private profile if the search interface offers it, or subscribe to [myCanLII query alerts](https://blog.canlii.org/tag/tips-and-tricks/). The [Ontario Court of Appeal](https://www.ontariocourts.ca/coa/decisions_main/about-decisions/) and the [Supreme Court of Canada](https://scc-csc.ca/contact/subscriptions-abonnements/) also offer release notifications. The watch checks a 21-day window and may miss unindexed, unpublished or delayed records.

An empty digest means the scan found no matches within its sources and date window. Confirm AI-generated evidence excerpts with the linked primary sources.

## Adapt your fork

Tell Codex, Claude Code, or another coding assistant: “Set up this fork for my research interests.” [AGENTS.md](AGENTS.md) describes the private configuration. Check the configured feeds with `python3 watch.py --feed-check` and run the offline checks with `python3 -m unittest`.

## Credit and citation

Original project concept and research direction by [EileenNa-Liu](https://github.com/EileenNa-Liu).
If this project informs a paper, presentation, or derivative project, please cite the original.

> EileenNa-Liu. (2026). *Anti-SLAPP Watch* [Computer software]. https://github.com/EileenNa-Liu/slapp-watch

GitHub provides APA and BibTeX citations through **Cite this repository**. Copies and substantial portions of the code must retain the copyright and permission notices under the [MIT License](LICENSE).
