# SafeAI

SafeAI checks a support answer against a reference policy. It returns a verdict
for each claim and includes the matching policy text when available. It uses
Python 3.10+ and the standard library, with no API key or network access needed.

## Run it

```sh
python checker.py examples/policy.txt examples/supported.txt
python -m unittest -v
```

Pass your own UTF-8 reference and answer files in the same order. The CLI writes
JSON and exits with code 0 when every claim is supported, 1 when any claim is
unsupported, or 2 for invalid input. From Python, call
`check_answer(reference, answer)` in `checker.py` to get an ordered list of
`Verdict` objects.

| Example | Expected verdicts |
| --- | --- |
| `examples/supported.txt` | Both claims match the policy. |
| `examples/unsupported.txt` | Both claims are unsupported: opened-item returns and store-paid shipping. |
| `examples/mixed.txt` | The refund method matches. The two-day timeline is unsupported. |

## How it works

The checker treats sentences, semicolon-separated clauses, and lines as claim
boundaries. It compares whole claims after normalizing case, whitespace, curly
apostrophes, and terminal periods or exclamation points. It also strips leading
list markers. An unsupported verdict means the checker found no matching clause.

Whole-claim matching misses valid paraphrases and facts that require combining
multiple policy statements. For example, it flags “Refunds go back to the card
you paid with” even when the surrounding context establishes that the customer
paid by card. It may also group claims joined by “and” or split abbreviations
such as “U.S.” A match can depend on surrounding policy text, such as an
eligibility heading, that changes how the matched claim should be read. The
checker evaluates claims present in the answer.
