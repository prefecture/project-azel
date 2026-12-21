# Project Azel publishing

Edit episodes.json and add a 1280 × 720 poster under art. Maintain the screening room links in the main site source and regenerate the section pages. Journal notes live in build.py. Run `python3 .tools/build.py` to refresh the episode pages, comparisons, journal, sitemap and RSS. A roadmap status change publishes a new feed item with a stable milestone and status ID.

Enable the blocking main branch check on each publishing checkout with `git config core.hooksPath .githooks`. Install Node 22, Chrome and Lighthouse 12.8.2. Set azel.lighthouse and azel.nodebin in local Git config if these are outside PATH. Run `python3 .tools/check.py --static` for the quick checks. A push from this checkout tests a clean archive of the outgoing commit before it can deploy. Browser audits cover the home, episode, comparison, journal and model templates. External video availability requires a live check.

GA4 events follow an interaction (comparison_drag, model_interaction, milestone_open), episode_open, then episode_play or youtube_outbound. The player reports episode_end on reaching the end. A chapter seek can reach the end without watching the entire video. Use an open funnel filtered by hostname saga.prefect.ltd. The entry_point parameter tracks recent activity in this tab. Analytics does not ingest sampler text.
