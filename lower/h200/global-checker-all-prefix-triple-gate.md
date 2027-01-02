# All pinned sources with a single prefix turn

In decoded frame 3, the grammar uses one of the 15 pinned sources,
one arbitrary turn, a unit-cost ABA or BAB triple, then any B word.
The five-turn access is charged. The selected-center guard is necessary
and sufficient for the entry to have the required selected readings
after the B suffix.

An independent literal enumeration checks all 245,760 spellings.
4,080 pass the selected-center guard. They reduce to 855 distinct
full-state entries. For each entry the bridge file supplies its cheapest
enumerated entry cost and a replayed B word from a pinned source at
no greater charged cost. The margins are 2 turns for 720 entries,
3 for 120, and 4 for 15.

Appending any B word to the bridge proves containment of the entire
grammar in the priced baseline. Shortest B prices can only improve
this bound. The baseline contains 13,996,800 distinct states at both
21 and 23, so the incremental state count and number of price
improvements are both zero. The named-slice complement of this union
is 1,019,744,590,219,603,200 at both budgets. It is not the complement
of all historical certificates or of all possible solutions.

The compressed TSV columns are full state, source index, four-turn
word, charged price, bridge source index, B word, charged bridge price.
A dash represents the empty word. All 855 bridges are independently
replayed and the literal enumeration checks the minimum entry costs.
The native checks use the physical 60-site model. They do not give a
Lean proof of the census or rule out longer prefixes, other triples,
other suffix boards, or unrestricted solutions.

From `lower/h200` run

    python3 -B global_checker_all_prefix_triple_gate.py
    python3 -B global_checker_all_prefix_triple_audit.py

The recorded runs took approximately 3 and 4 seconds, respectively,
including the B table and replay. No paid compute was used.
