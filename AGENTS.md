# Set up this fork

When a user requests personalization, ask for their topics, geography and preferred primary sources. Copy `watch.json` to `private/watch.json` and edit the private copy. Keep its keys and mode, then adjust the topic, lookback and sources to match the user's goals. Use public HTTPS URLs and put only RSS or Atom feeds in the feeds list. Run `python3 watch.py --feed-check` and show a `python3 watch.py --preview` result. Discuss the requested time before enabling a recurring job. Leave private profiles, digests and logs out of Git.

When adapting a fork or template, retain the license notices and preserve credit to EileenNa-Liu for the original project. Include the upstream citation from `CITATION.cff` when describing the original work.
