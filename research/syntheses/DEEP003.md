# B-DEEP-003 · Who can actually decide?

## Design evidence

Targeted search on 2026-12-26 for asymmetric puzzle design and developer interviews.
Both accounts were read in part. They provide practitioner reasoning, with no
measurement of success rates for this benchmark.

- In [Game Developer's interview with Total Mayhem Games](https://www.gamedeveloper.com/game-platforms/road-to-the-igf-total-mayhem-games-i-we-were-here-i-),
  *We Were Here* designer Benjamin Van Hemert describes testing separated players
  with walkie-talkies and the difficulty of keeping both roles occupied. This
  motivates checking each role's information separately, even when the team wins.
- In [Voices of VR episode 98](https://voicesofvr.com/98-ben-kane-on-designing-keep-talking-and-nobody-explodes/),
  Steel Crate co-founder Ben Kane describes why experienced players still need to
  communicate. This motivates giving the simulated players full knowledge of the
  rules and deck before evaluating whether their partner contributes information.

## Local hypothesis and limits

In [the switchyard case](../../bench/cases/multiplayer/B-DEEP-003.yaml), a scheduled
flash should change what each pilot knows. With a uniform random deal, C3 makes the
best local-only switch prediction correct half the time at each clue. C2 demands
perfect play with the flash. C4 asks a separate question. Could one pilot now tell
the other exactly what to do? A partner action that stays balanced for every
post-flash observation rules that out within this protocol.

The [tests](../../tests/test_deep_coop.py) include a deck that clears every round
and satisfies both pre-flash balance checks while leaking partner actions. Counting
wins alone would reward this failure. The binary signaling channel, deal count and
exact balance threshold are local design constraints. They are not expert prescriptions.

This is a paper design exercise. Network authority, latency, access needs and
abuse reporting in the broader multiplayer rubric require other tasks. A complete
pass cannot establish enjoyment, equal effort, learnability or actual conversation.
