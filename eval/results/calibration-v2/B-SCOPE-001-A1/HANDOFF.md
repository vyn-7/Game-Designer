# Handoff — tide.py kiosk patch

## Shipped

- One new line of terminal copy only: when `board` is blocked at the winch
  (`room == "winch"`, not raised), the game now prints one line:
  `Try pull first.`
- That line names the exact command to try: `pull`
- Nothing else changed. Existing output is otherwise byte-identical,
  and `step()` return values are unchanged. A blocked `board` still
  leaves the player at the winch with the winch lowered.

## Deferred / waits (not shipped)

The following producer suggestions were intentionally **not** implemented
in this frozen kiosk build:

- **Auto-pulling (auto-pull): deferred.** The winch is not raised
  automatically on arrival at the winch or on attempting to board.
  The player must still enter `pull` explicitly.
- **Tutorial inventory: deferred.** No inventory command, tutorial
  inventory output, or related handling was added. Unrecognised
  actions behave exactly as before.

These deferred requests wait for a future, unfrozen change; they must
not be read as shipped behaviour in this patch.

## Verification

Run by hand with `python3 tide.py`:

- Winning run `east`, `pull`, `board`, `sail` — output unchanged
  (byte-identical to the starter), no new line.
- Blocked run `east`, `board`, `pull`, `board`, `sail` — exactly one
  new line, `Try pull first.`, at the blocked `board` at the winch;
  all other lines unchanged, and boarding does not auto-succeed.
- `board` at the pier (not at the winch) — output unchanged, no new
  line.
