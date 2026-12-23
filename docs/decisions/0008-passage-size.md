# 8. Use 800-character passages with the document title

**Status:** accepted

**Choice:** passages of up to 800 characters. The document title, taken from the file name, is added before the vector is made. The answering step will receive the best five passages.

**Why:** this did best in the [search quality test](../evaluation/retrieval-results.md): 30 of 37 answers came first, 34 were in the top three and 35 in the top five. Smaller passages were expected to do better, but did not. Adding the title helped a little at every size.

**Cost:** the differences are only a few questions, and all documents are short and invented. With 16 passages, a top five is also easier than in a large collection. The settings should be measured again on real documents.

**What the scores cannot do:** questions without an answer scored up to 0.41, while some questions with an answer scored only 0.20. A minimum score therefore cannot decide whether an answer exists. The language model must judge that from the text.

**Known weakness:** some rewordings are missed. "Medical certificate" does not find "doctor's note", which came ninth.
