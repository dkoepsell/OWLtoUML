# Scholarly basis for the translation algorithms

This tool performs three distinct algorithmic jobs. Each rests on an
established body of research. The references below support the *approaches*
taken in the code; the implementation uses simplified variants where noted.

## 1. OWL/RDFS → UML mapping (`src/owl2uml/parse.py`)

The mapping rules — OWL classes → UML classes, `rdfs:subClassOf` →
generalization, `owl:ObjectProperty` with a class range → association,
`owl:DatatypeProperty` → attribute, `rdfs:label` for readable names — follow
the correspondences formalized in the ontology-to-UML literature.

- **OMG (2014).** *Ontology Definition Metamodel (ODM), Version 1.1.* Object
  Management Group. — The canonical, standardized mapping between OWL/RDFS and
  UML/MOF. The most authoritative reference for the parse rules.
- **Brockmans, S., Volz, R., Eberhart, A., & Löffler, P. (2004).** "Visual
  Modeling of OWL DL Ontologies Using UML." *ISWC 2004*, LNCS 3298, 198–213.
  Springer.
- **Cranefield, S. (2001).** "UML and the Semantic Web." *Proc. Int'l Semantic
  Web Working Symposium (SWWS).* — Early mapping of RDF/ontology classes and
  properties to UML class diagrams.
- **Baclawski, K., Kokar, M. K., Kogut, P. A., Hart, L., Smith, J., Letkowski,
  J., & Emery, P. (2002).** "Extending the Unified Modeling Language for
  ontology development." *Software and Systems Modeling*, 1(2), 142–156.
- **Kogut, P., Cranefield, S., Hart, L., et al. (2002).** "UML for ontology
  development." *The Knowledge Engineering Review*, 17(1), 61–64.
- **Gašević, D., Djurić, D., & Devedžić, V. (2009).** *Model Driven Engineering
  and Ontology Development* (2nd ed.). Springer.

## 2. Layer assignment / layered layout (`src/owl2uml/layout.py`, Graphviz `dot`)

`_assign_layers` computes each class's rank as `1 + max(parent depths)` over
generalization edges — textbook **longest-path layering** within the Sugiyama
layered-drawing framework, which is also what Graphviz `dot` implements.

- **Sugiyama, K., Tagawa, S., & Toda, M. (1981).** "Methods for visual
  understanding of hierarchical system structures." *IEEE Trans. Systems, Man,
  and Cybernetics*, 11(2), 109–125. — Origin of hierarchical/layered layout.
- **Gansner, E. R., Koutsofios, E., North, S. C., & Vo, K.-P. (1993).** "A
  technique for drawing directed graphs." *IEEE Trans. Software Engineering*,
  19(3), 214–230. — The algorithm behind `dot` (rank assignment, ordering,
  positioning).
- **Di Battista, G., Eades, P., Tamassia, R., & Tollis, I. G. (1999).** *Graph
  Drawing: Algorithms for the Visualization of Graphs.* Prentice Hall. —
  Standard reference; describes longest-path layering directly.

## 3. Large ontologies: layered at any size (`src/owl2uml/dot.py`)

Every diagram is laid out in layers by `dot`, however large. Above
`OWL2UML_FAST_LIMIT` classes (default 300) `dot` runs with limited crossing
minimization and network simplex (`nslimit`, `mclimit`, `searchsize`,
`remincross=false`). If a pass exceeds `OWL2UML_DOT_TIMEOUT` seconds (default
45), the diagram is laid out again in layers with crossing minimization
nearly off. The aspect-ratio search stops after `OWL2UML_FIT_BUDGET` seconds
(default 30) and keeps its best layout so far. There is no force-directed
(`sfdp`) fallback: it draws any class with many subclasses as a radial
starburst.

## Tooling

- **Ellson, J., Gansner, E., Koutsofios, L., North, S. C., & Woodhull, G.
  (2002).** "Graphviz — Open Source Graph Drawing Tools." *Graph Drawing
  (GD 2001)*, LNCS 2265, 483–484. Springer.

---

*Caveat:* the code implements simplified versions of these methods (e.g.
longest-path layering rather than `dot`'s full network-simplex ranking in its
own built-in layout pass). The **ODM** and **Brockmans et al.** are the primary
references for the core OWL→UML claim.
