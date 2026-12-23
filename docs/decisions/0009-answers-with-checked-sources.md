# 9. Let the model write answers, but let the program check the sources

**Status:** accepted, to be measured on the question set in Part B of Phase 7

**Choice:** Ollama runs granite4.1:8b on this computer. The model receives the best five passages and must return JSON: whether it found an answer, and short statements with the passage numbers behind them. The program refuses the whole answer if any statement has no source or names a passage that does not exist.

**Why:** the model is free under the Apache 2.0 license, needs about 5 GB, and is made for working with documents. Checking the numbers in code means a source can never be invented. Refusing is safer than showing a statement nobody can check.

**Protection against instructions hidden in documents:** passages are sent as data in their own JSON field, and the model is told not to follow them. The model has no tools and sees only passages the person may already read, so a successful trick could spoil an answer but not reach other data.

**Cost:** the program checks that a source exists, not that it truly supports the statement. A small model can still misread a passage. Answers arrive all at once, not word by word.
