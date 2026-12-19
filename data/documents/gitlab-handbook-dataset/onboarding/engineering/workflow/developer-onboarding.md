---
title: "Developer Onboarding"
description: "Awesome! You're about to become a GitLab developer! Here you'll find everything you need to start developing."
---

Awesome! You're about to become a GitLab developer!
Make sure you've checked out our [handbook](/handbook/) beforehand, so you get a feeling
of how we work at GitLab. Below you'll find everything you need to start developing.
If something is missing, add it (as goes with everything at GitLab)!

## GitLab Environments

We have multiple [GitLab environments](/handbook/engineering/infrastructure-platforms/environments/).

On those instances, please enable the
[performance bar](https://docs.gitlab.com/ee/administration/monitoring/performance/performance_bar.html)
by pressing <kbd>p</kbd> then <kbd>b</kbd> (even on production.)

Then, read how to use and enable the
[production Canary](/handbook/engineering/infrastructure-platforms/environments/canary-stage/)
on GitLab.com.

## Getting started with GitLab development

To start development, follow the [Caproni for GitLab](https://gitlab-org.gitlab.io/caproni/gitlab/) instructions.

## GitLab Repositories

GitLab consists of many subprojects. A curated list of GitLab Repositories
can be found at the [GitLab Engineering Projects](/handbook/engineering/projects/) page.

Almost all repositories are available on both GitLab.com and dev.gitlab.org. We
also mirror to dev.gitlab.org for availability reasons and [GitHub](https://github.com/gitlabhq)
for historical reasons.

All issues should be filed on GitLab.com.

## Infrastructure

For everything related to infrastructure, check out the
[Infrastructure handbook](/handbook/engineering/infrastructure/).
In particular [production architecture](/handbook/engineering/infrastructure-platforms/production/architecture/) might be useful for onboarding.

If you need a VPS for any reason, it's probably easiest to set one up at DigitalOcean. Ask another developer for access.

## Basics of GitLab development

### Workflow

Please see the [engineering workflow document](/handbook/engineering/workflow/) in the handbook and read
the [developer documentation](https://docs.gitlab.com/ee/development/).

### Security

Read the [developer security documentation](https://gitlab.com/gitlab-org/release/docs/blob/master/general/security/engineer.md) prior to working on a security issue.

### Quality

One of GitLab's strengths is its high quality of software. To achieve this we've
introduced some requirements to all source code that is contributed. All
requirements are mentioned in [the Contribution guide](https://about.gitlab.com/community/contribute/).
Make sure you read and follow it.

### Dependencies

GitLab can be installed through an Omnibus package or from source on different
Linux distributions and macOS. In order to maintain portability, we need to
avoid adding extra dependencies and use of exotic database extensions. Every
time you choose between changes in the application code or adding new
dependencies, you should give priority to the first because this is easier to
maintain and set up. If you still need to bring new dependencies to GitLab, ask
another developer or the CTO for advice.

### Develop with agents

We are moving toward agentic development as the default way of working in
engineering. Engineers are encouraged to use agents to write, test, and
improve code, and to delegate complete, longer-running tasks to agents. Your
onboarding is a good time to start working this way:

- Read the [AI-Assisted Development Playbook](/handbook/engineering/workflow/ai-assisted-development/)
  and [Duo-First Development](/handbook/engineering/workflow/duo-first-development/).
- Set up your tools with [AI in Developer Experience](/handbook/engineering/infrastructure-platforms/developer-experience/ai/).
- Give the agent a definition of done it can check, such as a failing test,
  and let automated verification catch problems before a person has to.
  Verification can go beyond tests: have the agent check API responses or
  exercise the UI in a browser, for example with Playwright.

You own the quality, security, and reliability of every change you ship,
whether you or an agent wrote it.

### Submit your code

Submit a merge request for every change you make. Every merge request gets the
review its risk calls for, instead of one rule for every change. For code that
is not in scope for SOX or other compliance controls, we are moving to
[risk-based review](/handbook/engineering/workflow/code-review/#risk-based-review):

| Risk | Review needed |
| ---- | ------------- |
| Low | No human review. The change merges once GitLab Duo's findings are addressed and all required checks pass. |
| Medium | One human reviewer. |
| High | A second, independent human reviewer. High-risk changes may include changes such as database schemas, authentication, authorization, billing, secrets, customer data, or public API contracts. |

At every risk level, the required checks are a green pipeline, clean security
scans, test coverage of close to 100% of changed lines, and functional tests
for new behavior. Changes subject to SOX or other compliance controls keep
their required reviews and approvals.

The [Code Review Guidelines](/handbook/engineering/workflow/code-review/)
describe which projects have adopted risk-based review, how a merge request
gets its risk rating, and who can approve and merge. Where they differ from
the summary above, the Code Review Guidelines apply.

When your merge request needs a human reviewer, request the review as soon as
the merge request is ready. A merge request that needs a review and has no
reviewer will probably be ignored and create unnecessary delays. We are
working toward a review cycle time of 24 hours or less.

Don't work on one task for multiple days before submitting a merge request.
Even the biggest task can be split into smaller tasks, and agents make it
practical to deliver each part as its own merge request. Smaller merge
requests are easier to rate as low risk, get better feedback, and merge
sooner. Where you can, keep high-risk changes apart from low-risk ones, as
described in [Iteration](/handbook/engineering/workflow/iteration/).

Unless the change is very minor, or is fixing a bug that was introduced in the
same version, create a changelog entry using the
[`Changelog` Git commit trailer](https://docs.gitlab.com/ee/development/changelog.html).
Do not include your name in the entry as we only do that to give recognition to
volunteer contributors.

### Working on GitLab EE (developer licenses)

Unlocking Premium and Ultimate features requires an active subscription.

GitLab team members can follow [these instructions](/handbook/support/internal-support/#unlock-premiumultimate-features-on-self-managed--gdk-for-team-members) to acquire or renew a subscription.

Wider community members should contact the [Developer Relations Engineering team](/handbook/marketing/developer-relations/engineering/community-contributors-workflows#contributing-to-the-gitlab-enterprise-edition-ee).

### Ruby Gems

Follow the [development guidelines for Ruby gems](https://docs.gitlab.com/ee/development/gems.html).

## Get involved with the wider community

- Become a [Merge Request Coach](/job-description-library/expert/merge-request-coach/)
- Join the [Community Discord](https://discord.gg/gitlab)
- Encourage teams to host [Community Office Hours](/handbook/marketing/developer-relations/engineering/community-contributors-workflows/#community-office-hours)
- Reach out to the [Developer Relations Engineering team](/handbook/marketing/developer-relations/engineering) on Slack in `#developer-relations-engineering`
- Involve the community in things you do
- Have conversations in public
- Triage team issues and label with `quick win` where applicable, especially in advance of [Hackathons](https://about.gitlab.com/community/hackathon/)
- Use the [Community Forks](https://gitlab.com/gitlab-community)
- Consider [live streaming](/handbook/marketing/marketing-operations/youtube/#public-or-private-streaming) and [pairing sessions](/handbook/marketing/developer-relations/engineering/community-pairing-sessions/), with team members and/or the community
- Record meetings for the [GitLab Unfiltered](https://www.youtube.com/channel/UCMtZ0sc1HHNtGGWZFDRTh5A) YouTube channel (handbook info [here](/handbook/marketing/marketing-operations/youtube/))
- Champion requests from community members and raise concerns internally
- Reach out offline to connect with community members on channels like X/Twitter or LinkedIn

## Relevant links

- [Engineering Handbook](/handbook/engineering/)
- [Engineering Workflow](/handbook/engineering/workflow/)
- [Product Handbook](/handbook/product/)
