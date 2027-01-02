# Labelled identities for the bounded prefix/triple gate

The generated table contains all 272 distinct four-turn words that
pass the selected-center guard for the 15 pinned sources, as checked by
the native generator. They have 57 distinct labelled actions. Every
word has a labelled-equal B-only replacement of length 0, 1 or 2.

`PrefixTripleWordRules.lean` checks the 272 identities on all 60
labelled sites in the kernel. Its `apply_rule` theorem transfers each
identity to any coloring. `PrefixTripleDomination.rule_bridge` checks
that every replacement uses only B moves and has length at most two.
Together with `union_dominated`, this gives a priced containment theorem
for arbitrary appended B suffixes. The native audit establishes which
words occur in the specified 15-source grammar. The kernel does not
check completeness of that native guard enumeration.

The 855 full-state receipts in the companion gate have only 57 distinct
chosen word pairs. They are all source-preserving. No extra states or
price improvements result against the 15-source inventory.

Regenerate or compare the identities from `lower/h200` using

    python3 -B global_checker_prefix_word_rules.py
    python3 -B global_checker_prefix_word_rules.py --write

With prerequisite oleans built, check from the repository root

    LEAN=lean
    export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
    "$LEAN" -j1 -o /private/tmp/fto-check23/PrefixTripleWordRules.olean lower/h200/PrefixTripleWordRules.lean
    "$LEAN" -j1 -o /private/tmp/PrefixTripleDomination.olean lower/h200/PrefixTripleDomination.lean

The reported axioms are propext, Classical.choice and Quot.sound.
No whole-slice supply is established.
