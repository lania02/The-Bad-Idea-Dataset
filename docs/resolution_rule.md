# Resolution decision rule (G3)

The single rule that decides when a `bet-only` record may become `resolved` as a
**failure**. It is deliberately falsifiable and machine-checkable, so forward-resolution
(M4) can be handed to an agent without "use judgment about the citation trajectory".

## Rule

A bet resolves to a negative outcome (`failed` / `refuted` / `superseded` / `dead-end`)
**if and only if**:

```
(today − bet.ex_ante_timestamp) ≥ N years
AND (
      ≥ M independent subsequent works EXPLICITLY supersede or refute the direction
   OR a documented passed-proxy-failed-real event exists
)
```

Otherwise the record stays `bet-only`. **Low citation count alone never resolves a bet**
— "not cited" conflates *failed* with *too early* with *file-drawered*, which is the exact
confound this project exists to avoid.

### Parameters (DECISIONS.md #2)

| param | meaning | default |
|---|---|---|
| `N` | min years elapsed since the bet, before it may resolve as failed | **3** |
| `M` | min independent works that explicitly supersede/refute | **2** |

"Independent" = different last-author group from the bet and from each other.
"Explicitly" = the superseding work *names* the direction as dominated/refuted, not merely
proposes an alternative.

## passed-proxy-failed-real

A distinct, stronger resolution path: a direction that **passed a fast proxy / invariant
but failed the slow real target**. Examples: reward-model score up while true preference
falls (`arXiv:2210.10760`); a policy that satisfies a spectral stability condition ρ(J)<1
but worsens real welfare. This is the highest-value negative because attribution is clean
— we know *why* it failed (the proxy decoupled from the target), which is precisely the
invariant⊊validator gap. Such records set `resolution.passed_proxy_failed_real: true` and
may resolve **without** waiting for N years, since the decoupling is directly observed.

## Why the quant lens

This mirrors out-of-sample discipline in systematic trading: `ex_ante_timestamp` is the
point-in-time stamp (no lookahead), the N-year window is the holdout horizon, and
`passed_proxy_failed_real` is a backtest-passed / live-failed event. The methodology for
avoiding survivorship and lookahead bias is borrowed wholesale.
