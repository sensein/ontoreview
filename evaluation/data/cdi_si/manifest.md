# CDI / SI ontologies

Known groups and each ontology's own scientific domain D (OECD field), set in `INTEROP` in `scripts/01_make_datasets.py`. Upper-level: foundational ontologies. Cross-domain: documented reuse across scientific fields. Domain-specific: built for one field.

Sheets to fill in (entries are kept when the datasets are rebuilt):

- `expert_ranking.csv`: each expert ranks all ontologies in their column, 1 = most usable outside its own field, without seeing the groups or any score. Every rank 1–N once.
- `reuse.csv`: observed adoption, e.g. the number of vocabularies that reuse it in LOV (`reused_by_lov`) and the number of OLS ontologies that import or reuse it (`reused_by_ols`), with where and when it was counted (`source_note`).
- `si_domain_review.csv` (written by `scripts/07_cdi_si.py`): for each domain SI counts, an expert answers `yes` or `no` in `verdict`: do the listed correspondences really link the ontology to that field?

## Ontologies (14)

| ontology | group | own domain D |
|---|---|---|
| bfo | upper | 6.3 Philosophy, ethics and religion |
| dcat | cross-domain | 1.2 Computer and information sciences |
| dul | upper | 6.3 Philosophy, ethics and religion |
| duo | domain-specific | 3.3 Health sciences |
| gufo | upper | 6.3 Philosophy, ethics and religion |
| iao | cross-domain | 1.2 Computer and information sciences |
| mf | domain-specific | 5.1 Psychology |
| obcs | domain-specific | 1.1 Mathematics |
| ogms | domain-specific | 3.2 Clinical medicine |
| prov | cross-domain | 1.2 Computer and information sciences |
| saref | domain-specific | 2.2 Electrical engineering, electronic engineering, information engineering |
| sosa | cross-domain | 1.2 Computer and information sciences |
| ssn | cross-domain | 1.2 Computer and information sciences |
| time | cross-domain | 1.2 Computer and information sciences |
