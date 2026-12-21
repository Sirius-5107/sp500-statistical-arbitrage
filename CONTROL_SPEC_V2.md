# Unconditional control v2 — implementation specification

This is a post-audit revision, not the original pre-result specification.
It retains the reconstructed universe, formation models, thresholds, holding
limit, position sizing and modeled costs. Earlier results remain separate.

1. Each qualifying pair has an entry state. A newly qualified pair starts
   armed (including after a gap in qualification); its first eligible close
   may trigger an entry. An observed `|z| < 2` arms the pair; `|z| >= 4`
   disarms it. An armed observation in `2 <= |z| < 4` consumes the first
   touch even when occupancy, eligibility, capacity or a missing next open
   prevents a fill. Another attempt requires a subsequent inside observation.
   An unavailable z-score does not change the state.
2. Continuously qualifying pairs carry the entry state across monthly
   refreshes. Evaluate the new fitted spread at the selection close; it may
   re-arm only if inside the entry boundary. Open positions retain their entry
   parameters and sizing. A pair absent from the new month requests exit.
   The first selection close is processed before the first eligible open.
3. Enter at the next session's available open using signal-day eligibility.
   Opening gaps do not change the close-generated signal. Exit requests are
   latched at their first trigger until both legs have valid opening prices.
   If qualification expires while an exit is pending, preserve its first reason.
4. A held leg with a missing/nonpositive open or close uses its own latest
   previously observed valid mark for valuation and borrow only; never fill
   at a stale mark. A missing held price requests data-failure liquidation
   (unless already pending). Block new entry when any still-held leg lacks
   its current open mark. Log the stale marks and the remaining open positions.
5. Performance includes the initial capital observation, the observed
   marked equity at the end, and realized trades separately. No terminal
   liquidation at a fictional price. The gross cap is measured against NAV
   before entry costs; market movements can produce exposure above the cap.

The first-observation convention and new-month state handling are explicit
design choices, not claims of an independently optimized strategy. The
earlier result was inspected before this revision, so the historical sample
is not untouched evidence for selecting these rules.
