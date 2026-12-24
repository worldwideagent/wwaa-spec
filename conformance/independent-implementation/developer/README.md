# Examination with an outside developer

**Repeat this before each release of a published SDK (IIC-05)**

The question is whether somebody who knows only the published material can connect an existing application. The answer is worth something only when the developer really is an outsider. Use a person or a coding agent that has not worked on the protocol or the SDK, and tell them nothing that is not in the list.

## Supply only this

1. The SDK as an installed package. Reading its source is allowed and gets written down as a gap in the guide, with the reason and the time.
2. The published guide of the SDK and the texts of the profile.
3. An existing application with its own tests. [refunddesk/](refunddesk/desk.py) is a small one. It posts refunds, has its own rules and knows nothing about WWAP. A real application is better.
4. This page.

No internal explanations, no discussions, no earlier reports.

## Task

**Part 1. Connect the application.** Follow the guide from the start. Make the application discoverable as a service. It keeps the last word about each of its effects, and its own tests still pass. Then test: a permitted operation, an operation that a later policy forbids, an unavailable policy, a lost reply with a second delivery, a withdrawn offer, an expired offer, a provider without history, a changed release.

**Part 2. Use every starter.** For each one that the SDK offers: create it, run its checker, run its integration, read every file, connect a small native record that you make up, and give it a correct, a contradicting and an incomplete record. Write down what a real system would still need.

```sh
python -m wwaa_core.verticals list
python -m wwaa_core.verticals init standing ./standing-kit
python -m wwaa_core.service_starter check ./standing-kit
python ./standing-kit/integration.py
python -m wwaa_core.verticals demo
python -m wwaa_core.service_demo
```

**Part 3. Make the usual mistakes.** An extra field in an offer. A wrong precision. Other terms under the same release. A price without a settlement role. Expected answers left in the challenge. An offer that promises more than the program does. Which ones get noticed, with which message? Which ones look fine and are wrong?

## Write down

| Record | How |
| --- | --- |
| Time to the first working result | From the clock |
| Manual changes | Counted |
| Assumptions, and what was misunderstood first | In your words |
| Integrations that look valid and are wrong | With the output |
| Missing functions, needless dependencies, what could be generated | As a list |
| Each generated file | Against the questions below |
| Every command | With time, exit code and output |

Judge each generated file. Is it usable without inside knowledge? Does it say who does what? Is its authority bounded by default? Does it demand explicit permission for a consequence? Does it leave the business logic where it is? Does it check the negotiated profile? Does it handle a missing answer? Are its messages useful? Is it free of a preferred vendor? Are its test cases meaningful? Does it support independent evidence? Does it work from the installed package?

## Afterwards

Keep the first result unchanged. Correct the guide, the templates or the SDK. Then repeat the examination with another outsider, since the first one knows too much by now. The first pair of results is [here](../reports/core-104/CORE-104-DEVELOPER-EXPERIENCE.md).
