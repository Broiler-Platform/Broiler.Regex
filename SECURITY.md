# Security

**Please do not report a vulnerability in a public issue, pull request or discussion.**

Report it privately to the maintainer on GitHub: open this repository's **Security** tab and choose **Report a vulnerability**. Only you and the maintainer can see the report.

Please say:

- what an attacker can do, and what they need for it;
- the package and version, or the commit;
- the smallest input or program that shows it.

## The shared JavaScript libraries

The `Broiler.ECMAScript.*`, `Broiler.Unicode.*` and `Broiler.Regex` packages are used by two engines, Broiler.JS and Broiler.VM. A vulnerability in one of them can be reported in any of their
repositories. The fix is released for both engines together.

## What to expect

One person maintains this project, and every package is a preview. There is no promised response time and no bounty. You will get an answer in the report, and credit in the published
advisory if you want it.

Fixes go into the next release. Earlier previews are not patched.
