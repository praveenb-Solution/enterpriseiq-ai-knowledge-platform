# 6. Use all-MiniLM-L6-v2 for vectors

**Status:** accepted, and measured in [decision 8](0008-passage-size.md)

**Choice:** the Sentence Transformers model all-MiniLM-L6-v2, running on the processor. It is downloaded once by a script. The running program never goes online for it.

**Why:** it is small, free to use, and its 384 numbers match the database column. Document text never leaves the computer.

**Cost:** it works best in English and reads only the first 256 word pieces of a passage, so passages are kept to about 800 characters. Vectors made in different ways cannot be compared, so each document stores how its vectors were made and `scripts/reindex.py` updates old documents.
