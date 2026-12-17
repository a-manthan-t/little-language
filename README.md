# A Little Programming Language

This is a simple, strictly typed programming language implemented in Python with a REPL to use it in.

Run the REPL with `uv`:

```bash
uv run main.py
```
Sample:

```bash
# Calculating factorials:
i = 0
f = 1
while i < 5 do -> i = i + 1 -> f = f * i done
f
# 120
```

Alternatively run a code string with:

```bash
uv run main.py <<< "1 + 2 * 3"
7
```

Supports:

```bash
# Print variable - may be an integer or a boolean
x

# Chained assignment/reassignment (if type matches).
# Returns assigned value.
x = y = 3

while [cond] do [block] done

# Returns last statement's value (branches must match type)
if [cond] then [block] else [block] fi

# No-op
pass

# Sequence of statements
-> [block] -> [block]

# Usual math expressions are available (`//` is integer division)
```
