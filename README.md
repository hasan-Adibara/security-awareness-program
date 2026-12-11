# Security awareness: measure decisions, not module completions

"Our click rate is down to four percent," the CISO told me, "so we're in good shape, right?" I did not answer immediately, because my day job for over a decade has been exploiting whatever the awareness program left standing -- and it usually leaves plenty. Completion rate measures that an employee sat through a module; it says nothing about whether the next credential-harvesting page gets their password. My thesis: the unit of measurement in awareness is a decision, not a score -- report or delete, challenge or comply, approve or deny -- and a program is working only when it changes those decisions for the population an attacker would actually select. Everything below is how to build a program measured that way, with the measurement mechanics that keep it honest.

## The decision inventory: small, concrete, and owned by sysadmins too

A behavior-based program starts by enumerating the handful of decisions that actually decide security outcomes in your environment. Usually they are few: report or delete a suspicious message; challenge or comply with an unusual payment request; use the password manager or reuse a password; approve or deny an MFA prompt; plug in or ignore the unknown USB. For each decision you need a baseline measurement that is not self-reported -- phishing simulations for the reporting decision, payment-process red-team tests for the fraud decision, planted USB drops for the physical decision. Self-assessment surveys will tell you employees are confident; my social-engineering calls will tell you confidence is not competence. The inventory earns its keep when each decision has a named measurement pipeline behind it:

```
# decision inventory -- one row per decision, no self-report columns
decision            instrument                  metric          cycle
report message      phishing simulation         report rate,    quarterly
                                                ttr median
challenge payment   process red-team drill      % callback to   semiannual
change                                          known number
deny MFA push       push-bombing (consented)    % denied,       semiannual
                                                % reported
verify caller ID    helpdesk vishing artifact   % documented    per campaign
                    test                        verification
ignore unknown USB  planted-device drill        % reported      annual
```

Each of these decisions has an administrator-shaped twin: the helpdesk agent who resets an MFA over the phone, the finance clerk who approves a bank-detail change, the engineer who approves a CI runner change. Your program is incomplete until the highest-value decision-makers are measured, and those are almost never the people who complete the most modules.

## The forgetting curve is the real adversary: a mental model for cadence

The frame that organizes training design for me is **the decay budget**: every unit of training starts decaying immediately, and the decay is fast enough that an annual program spends its entire budget on a memory that has already left the building. The retention research puts the loss at roughly half within days; my operational version, tuned to campaigns, is blunter: a behavior drilled in January is barely measurable in the June simulation unless something in between rehearsed it. The arithmetic converts directly into design: a one-hour annual module decays to near zero inside a quarter, while the same budget as twelve five-minute touches keeps the behavior above the decay floor continuously, because spacing beats duration. It also explains what campaigns show: the employees who resist my pretexts are rarely the ones with the most completions -- they are the ones with a recent story, a colleague who got hit, a manager who reported something last month. Stories are rehearsal; they reset the decay clock for the whole team. Budget in exposures-per-quarter, not hours-per-year.

## Culture is what happens when no test is running

The reason simulations plateau is that they teach pattern matching, not judgment: employees learn that THIS template is bad; attackers change the template. What transfers is a norm -- it is normal here to be suspicious, normal to ask, normal to report without embarrassment. If reporting a suspicious email triggers a weeks-long audit of the reporter, reporting dies. If the CFO's office mocks the training, the finance team inherits the mockery by Friday. The organizations that resisted my social engineering did not have better slides -- they had managers who visibly reported things themselves and never punished a false alarm. This is why I distrust programs owned entirely by the security team: security can teach, but it cannot set the social cost of caution. Awareness is a leadership product that security enables, and no gamification substitutes for a manager who says "good catch" in public.

## Measurement design that resists gaming

The mechanics of a gaming-resistant measurement system deserve as much attention as the metrics themselves. Separate the source of truth from the people judged by it: results flow to a platform the awareness team does not administer, and raw click and report data are available for independent re-computation. Prefer distributions over averages: report the median and the tail -- what percentage of finance staff failed the payment-fraud drill -- because averages hide exactly the population an attacker selects for. Time-decay every result: a passing score from fourteen months ago is not a passing score -- employees forget, attackers rotate techniques. Trend cohorts rather than snapshots: the question is whether the people who failed last quarter improved this quarter, which individual-level tracking answers and org-level percentages cannot. The decision-level dashboard I build:

| Decision | Measurement instrument | Metric | Decay / cycle |
|---|---|---|---|
| report suspicious message | phishing simulation | report rate, time-to-report | quarterly |
| challenge payment change | process red-team drill | % challenged via known-number callback | semiannual |
| deny unexpected MFA push | push-bombing test (consented) | % denied / % reported | semiannual |
| helpdesk identity verification | vishing artifact test | % requiring documented verification | per campaign |
| unknown media | planted-device drill | % reported not plugged | annual |

These are the same instincts you would apply to anti-fraud control design, and for the same reason: any measurement tied to consequences will attract optimization, so design the measurement to cost more to game than to satisfy honestly.

## The operator's decision path: building the program that survives contact

The design tree starts with the population, and the first fork quietly decides whether the program measures anything real. **Fork one: leadership wants a number for the whole company.** The tempting move is one simulation, one click rate, one everyone-gets-the-same-email campaign -- cheap, uniform, board-ready. Wrong turn: a single org-wide number averages away exactly the populations that matter; my finance-team failure rates on payment-fraud drills run several times the general click rate, and one blended number erases that. The right move is segmentation by decision exposure first, aggregation only for the audit artifact. **Fork two: a high-value department refuses measurement -- "our people are too busy for drills."** The tempting move is to skip them and note it in the report. Wrong turn: the department that refuses the drill is usually the one whose decisions carry the money, and the refusal itself is a risk statement -- an attacker does not respect busy calendars. The right move is to shrink the instrument, not abandon it: a ten-minute tabletop of one payment request, run inside their own staff meeting, measures the core decision at a cost nobody can refuse. **Fork three: the metrics plateau -- click rates flat, report rates flat, two years running.** The tempting move is to celebrate stability or push harder on the same lures. Wrong turn: the plateau means the instrument has stopped teaching; the remaining clickers are not reachable by the same lure class, and repeating it trains template recognition, not judgment. The right move is to change the instrument -- multi-stage SMS-then-email lures, voice-channel tests, role-specific drills -- and accept the broken trend line. The forks share one instinct: every comfortable default (one number, skip the refusers, keep the trend) optimizes the program's paperwork at the expense of its measurement, and the paperwork is not what the attacker tests.

## The reporting path is a detection pipeline -- build it like one

The highest-value behavior your program can produce is the unsolicited employee report, because it is the one sensor that sees things your SIEM cannot: the voice call, the hallway conversation, the context that a domain is wrong. Acknowledge within minutes, give specific feedback, and publish anonymized outcomes: "the invoice-fraud attempt reported on Tuesday was blocked because someone called the vendor on a known number." Each published outcome is a calibration example that trains the whole population at once; a single well-told story about a blocked wire fraud has changed reporting rates more than a year of annual training. The mechanics matter: one-click reporting from the mail client, no login walls, no blame on attachments, nobody mocked for over-reporting. From the defender's side, the reporting path generates its own telemetry: the report-button event feed into the SOC queue with message-id and gateway verdict attached, acknowledgement latency per report, and the disposition rate of reported mail. The feed should be built like any other sensor pipeline, because a report that arrives and goes nowhere is worse than no report -- it teaches the reporter that reporting is theater:

```
# report-button event schema (what the SOC queue should receive)
{
  "event": "user_report",          # distinct alert class in the SOC queue
  "message_id": "<msg-id>",        # links back to gateway verdict
  "reported_by_role": "finance",   # never the individual, always the role
  "ack_latency_target_min": 15,    # measured and reported per week
  "disposition": "malicious|simulated|benign"
}
```

A missed detection you learn about in three minutes from a clerk is cheaper than one you learn about from the attacker's C2 traffic.

## Segmentation, cadence, and the humility of small doses

One-size annual training optimizes for the audit, not the adversary. Split the population by risk and role: finance gets payment-fraud drills including consented live social-engineering calls; engineers get secure-development reinforcement tied to real defects from your own code reviews; executives get whaling simulations because they are the highest-value targets and the least supervised; everyone gets short, frequent, context-specific touches instead of a yearly marathon. When someone fails, respond with practice, not punishment: punitive simulation programs get discovered by employees, and then you are measuring your workforce's ability to hide. One honest note about measurement ceilings: simulation metrics saturate. After a few quarters, click rates stop moving no matter what you do -- that is the signal to change the instrument (multi-stage lures, voice tests, role-specific drills), not to celebrate the plateau.

## The cost accounting: what awareness actually costs, per unit of effect

Awareness budgets deserve the same arithmetic as any control. A typical enterprise module program costs tens of dollars per employee per year in licenses plus two to four hours of staff time -- well over a hundred dollars per employee annually for an instrument whose effect decays within a quarter; the same money as quarterly five-minute micro-drills reaches each decision four times a year and stays above the decay floor. The measurement side has its own price: for a thousand employees, a well-run quarterly campaign is realistically a person-week per quarter -- cheap per decision measured, expensive per vanity metric. The loudest step is the consented social-engineering call against finance or the help desk: live confusion, possible incident reports, real emotional cost -- which is why those tests are scheduled, scripted, artifact-bounded, and debriefed. The quietest step with the highest compounding return is publishing the outcome story: near-zero cost, and it resets the decay clock.

## Where programs fail, and the recovery that preserves the measurement

Failure in awareness programs arrives wearing success, and the recovery paths diverge early. **Click rate falls while payment-fraud drill results stay terrible.** You notice when the two instruments disagree. Wrong recovery: report the click rate and call it a win. Right recovery: read the disagreement as the finding -- email-template recognition improved, decision behavior did not -- and shift budget toward the decision instruments that are actually failing. **A manager punishes a clicker.** You notice from report rates in that team falling the following quarter. Wrong recovery: nothing, because the manager is senior and it was "just a talk." Right recovery: immediate policy reinforcement from above and a published good-catch acknowledgment in that team -- the repair has to be as visible as the damage. **The SOC stops acknowledging reports; acknowledgment latency drifts to days.** Wrong recovery: tell staff to keep reporting anyway. Right recovery: treat acknowledgment latency as a program KPI with an owner, and until it recovers, stop campaigns -- a reporting path that files into silence is actively untraining the behavior every campaign is meant to build. **Executives exempt themselves from measurement.** Wrong recovery: accept the exemption. Right recovery: run the whaling simulation under the board's own governance mandate, or record the exemption in the risk register -- unmeasured executives are the population attackers select first, and the exemption is a decision someone should have to sign. The meta-pattern: every failure here corrodes the reporting behavior first, because reporting is the program's only bidirectional channel, and a channel that punishes or echoes into silence dies.

The takeaway I will put my name on: an awareness program is working when your employees are harder to fool than your technical controls -- and you will never know that from a completion rate, only from what people actually do when nobody is scoring them.

## The dialectic: the strongest alternative to awareness is engineering the decision away -- and the residual human surface is smaller than vendors claim but bigger than architects hope

Engineer the decision away: remove the payment path that the fraud call exploits, make the credential-reset flow require an in-person or device-bound step, default the wire transfer to a two-person rule. Every decision eliminated is a decision no simulation needs to train. The residual surface -- the calls and emails that have no engineered alternative -- is smaller than awareness vendors imply (they sell training, so every decision needs training) and bigger than architects hope (finance and helpdesk operations have irreducible human judgment at their core). So the program's honest shape: eliminate what can be eliminated, engineer what cannot, and spend the simulation budget on the residue. The dialectic's edge: who decides what is residue? The operators who take the calls, not the security team -- which is why the decision inventory earlier in this file is built from sysadmin and finance interviews rather than from a framework. What about the decision that cannot be engineered and cannot be trained, the CEO-level payment request from a lookalike domain? That one is handled by process design (callback verification against a directory-sourced number, enforced by the finance system), and the awareness program's contribution is making sure the people involved know the process exists. Culture is the name for that knowledge when it is actually used under time pressure, and it is built by rehearsal -- which is what the simulation, properly scoped, is.

## End-to-end trace: one payment-fraud attempt from pretext to callback

Follow the attempt and every control it meets. (1) Recon -- the adversary assembles the target from public sources: org chart, vendor names from an industry directory, an executive's travel from social posts; none of this touches your telemetry, so the first observable event is the attack itself. (2) First human -- an AP clerk reads it, notices the urgency, and follows the reporting path drilled in the last cycle: forward to the fraud mailbox, do not reply; eleven minutes elapse, which the helpdesk telemetry later measures. (3) Verification -- the finance process requires a callback to the vendor's number on file; the adversary's pretext dies here, and the attempt is over in under an hour. (4) Learning loop -- the attempt (or drill) feeds the reporting-latency metric, the lure corpus, and the next cycle's drill design; the lookalike domain from step 2 gets actioned because the trace made its cost visible. Seven steps, and only one of them is a human making a security judgment -- which is the ratio the whole program is engineered to produce.

## Actor tiers on the same weakness

A commodity fraud operator runs invoice-redirect scams at volume against many small targets; callback rules and AP hygiene defeat them, and their persistence comes from scale, not skill. A targeted adversary spends weeks building the pretext for one organization and times the request to the CFO's travel; they defeat training-quality judgment, and only the engineered verification step survives them. A patient intrusion set pairs the pretext with real internal context stolen from a mailbox compromise, at which point even the callback can be defeated by a compromised directory -- the tier that forces the two-person rule and out-of-band channel verification rather than any single control. 

## Detection artifact: helpdesk identity-verification failure telemetry

```text
# detection_artifact: identity-verification failure telemetry
# intent: make the social-engineering battlefield observable
DATA:      helpdesk tickets tagged reset/credential/access, with per-request
           verification step outcomes (knowledge check, callback, device)
METRIC-A:  failure rate per verification step, weekly (rising = probing)
METRIC-B:  time from suspicious contact to report, per cohort, trended
METRIC-C:  reset requests completed WITHOUT a recorded verification step
           -> P2 audit trail gap (process bypass, possibly insider-assisted)
ALERT:     repeated failed verification for one identity in 24h -> P2,
           correlate with password-reset queue pressure
TUNE:      quarterly against incident postmortems and drill outcomes
```

Metric-C is the sleeper: it detects the process being bypassed, which is how real social-engineering successes actually enter the record.

## What I would hunt next

Two threads. First: residue measurement -- inventory the organization's human decisions that have no engineered alternative, and track how that list shrinks per quarter; the shrink rate is a better program KPI than any simulation statistic. Both require treating the program as a measurement instrument first, which is the standard this file has applied to every metric it kept.

## Proof of concept

`v5-poc/security-awareness-program-poc.py` is the measurement pipeline behind the decision inventory: per-cohort report rate, median time-to-report, cohort trend with an explicit plateau flag, and a blended org-wide rate printed last so you can watch it hide the finance tail. `--selftest` asserts the fixture's shape -- finance improving, engineering flat, median time-to-report falling.

```
$ python security-awareness-program-poc.py
decision: report_message
  engineering  2026-Q3   rate=34%   median-ttr=58 min
  finance      2026-Q3   rate=21%   median-ttr=40 min
  finance      2026-Q4   rate=38%   median-ttr=17 min
  trend engineering  +3% -> flat (plateau)
  trend finance      +16% -> improving

blended org-wide rate: 31.3%   <-- hides the finance tail entirely
```

The numbers come from the embedded fixture; against your own export the same shape appears, and a flat trend line is the signal to change the instrument, not to celebrate stability.

## The lab

`v5-lab/security-awareness-program-lab.yml` runs the analyzer in a no-network Python container over the embedded fixture, or over `awareness-export.csv` if you drop your own quarterly export next to it. Ten minutes, zero dependencies.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
