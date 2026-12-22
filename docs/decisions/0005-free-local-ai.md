# 5. Run the AI locally with free software

**Status:** accepted

**Choice:** Ollama for answers and Sentence Transformers for vectors. PDFs are read with pypdf, not PyMuPDF.

**Why:** documents stay on the computer and there are no usage fees. pypdf has a permissive license, while PyMuPDF uses the AGPL or a paid license. Ollama runs directly on the Mac because Docker cannot use its graphics chip.

**Cost:** small local models are less accurate than large paid ones. The model sits behind one interface, so another provider can be added.
