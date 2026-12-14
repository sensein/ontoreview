# Cross-domain and scientific interoperability

OntoReview 1.0.13. References: term database + OLS discovery; default parameters (tau 0.5, rho_sub 0.8, gamma 0.8, k_max 3, N 10, beta 1, theta 0.5, theta_s 0.3).

## Known groups

| ontology | group | own domain | references | Align | Gen | CDI | CDI >= theta | CDI w/o upper | SI | SI without upper filter | covered domains |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| bfo | upper | 6.3 | 10 | 0.476 | 0.406 | 0.438 | no | 0.097 | 0 | 5 | – |
| dul | upper | 6.3 | 10 | 0.454 | 0.433 | 0.443 | no | 0.443 | 1 | 1 | 3.2 Clinical medicine |
| gufo | upper | 6.3 | 10 | 0.231 | 0.483 | 0.312 | no | 0.274 | 0 | 0 | – |
| dcat | cross-domain | 1.2 | 10 | 0.617 | 0.364 | 0.458 | no | 0.458 | 1 | 1 | 3.2 Clinical medicine |
| iao | cross-domain | 1.2 | 10 | 0.901 | 0.366 | 0.521 | yes | 0.521 | 4 | 4 | 1.4 Chemical sciences; 3.2 Clinical medicine; 3.3 Health sciences; 4.1 Agriculture, forestry, and fisheries |
| prov | cross-domain | 1.2 | 10 | 0.450 | 0.258 | 0.328 | no | 0.328 | 2 | 2 | 1.5 Earth and related environmental sciences; 5.5 Law |
| sosa | cross-domain | 1.2 | 10 | 0.411 | 0.366 | 0.388 | no | 0.388 | 1 | 1 | 1.5 Earth and related environmental sciences |
| ssn | cross-domain | 1.2 | 10 | 0.471 | 0.454 | 0.463 | no | 0.463 | 1 | 1 | 3.2 Clinical medicine |
| time | cross-domain | 1.2 | 10 | 0.410 | 0.332 | 0.367 | no | 0.367 | 0 | 0 | – |
| duo | domain-specific | 3.3 | 10 | 0.975 | 0.381 | 0.548 | yes | 0.548 | 1 | 1 | 3.2 Clinical medicine |
| mf | domain-specific | 5.1 | 10 | 1.000 | 0.374 | 0.544 | yes | 0.544 | 1 | 1 | 3.2 Clinical medicine |
| obcs | domain-specific | 1.1 | 10 | 0.576 | 0.406 | 0.477 | no | 0.477 | 1 | 1 | 3.2 Clinical medicine |
| ogms | domain-specific | 3.2 | 10 | 1.000 | 0.309 | 0.473 | no | 0.473 | 0 | 0 | – |
| saref | domain-specific | 2.2 | 10 | 0.395 | 0.370 | 0.382 | no | 0.382 | 0 | 0 | – |

| group | ontologies | mean Align | mean Gen | mean CDI | mean SI |
|---|---:|---:|---:|---:|---:|
| upper | 3 | 0.387 | 0.440 | 0.398 | 0.333 |
| cross-domain | 6 | 0.543 | 0.357 | 0.421 | 1.500 |
| domain-specific | 5 | 0.789 | 0.368 | 0.485 | 0.600 |

AUC, cross-domain vs domain-specific (probability that a cross-domain ontology scores higher; 0.5 = no separation):

| score | AUC |
|---|---:|
| align | 0.267 |
| gen | 0.300 |
| cdi | 0.200 |
| cdi_no_upper | 0.200 |
| si | 0.717 |

## Validation against independent references

**Expert ranking:** no complete column in `data/cdi_si/expert_ranking.csv` yet.

**Observed reuse, `reused_by_lov`:** fewer than 5 ontologies filled in `data/cdi_si/reuse.csv`.

**Observed reuse, `reused_by_ols`:** fewer than 5 ontologies filled in `data/cdi_si/reuse.csv`.

**Covered SI domains:** 13 in `data/cdi_si/si_domain_review.csv`; reviewed 0.
Changed evidence needs a fresh verdict. Superseded and retired rows are retained in the sheet and excluded from current metrics.


## Upper-level filter

Without the filter, upper-level reference ontologies are classified into a domain like any other, and correspondences to upper-level entities count.

Mean SI with the filter 0.93, without 1.29; ontologies whose SI changes: 1/14.

## Sensitivity (one parameter at a time)

| parameter | value | Kendall tau_b of CDI ranking vs default | CDI >= theta | AUC of CDI (cross vs domain) | mean SI |
|---|---:|---:|---:|---:|---:|
| tau | 0.3 | 0.93 | 3/14 | 0.17 | 1.43 |
| tau | 0.4 | 0.93 | 3/14 | 0.17 | 1.36 |
| tau | 0.5 (default) | 1.00 | 3/14 | 0.20 | 0.93 |
| tau | 0.6 | 0.89 | 3/14 | 0.30 | 0.79 |
| tau | 0.7 | 0.82 | 3/14 | 0.33 | 0.79 |
| rho_sub | 0.6 | 0.82 | 3/14 | 0.33 | 0.79 |
| rho_sub | 0.7 | 0.93 | 3/14 | 0.27 | 0.93 |
| rho_sub | 0.8 (default) | 1.00 | 3/14 | 0.20 | 0.93 |
| rho_sub | 0.9 | 0.91 | 3/14 | 0.17 | 1.50 |
| rho_sub | 1.0 | 0.85 | 4/14 | 0.17 | 1.71 |
| gamma | 0.6 | 0.82 | 3/14 | 0.33 | 0.79 |
| gamma | 0.7 | 0.96 | 3/14 | 0.23 | 0.93 |
| gamma | 0.8 (default) | 1.00 | 3/14 | 0.20 | 0.93 |
| gamma | 0.9 | 0.87 | 3/14 | 0.17 | 1.86 |
| gamma | 1.0 | 0.82 | 4/14 | 0.17 | 2.00 |
| k_max | 0 | 0.82 | 3/14 | 0.33 | 0.79 |
| k_max | 1 | 0.98 | 3/14 | 0.20 | 0.93 |
| k_max | 2 | 1.00 | 3/14 | 0.20 | 0.93 |
| k_max | 3 (default) | 1.00 | 3/14 | 0.20 | 0.93 |
| beta | 0.5 | 0.45 | 0/14 | 0.33 | 1.86 |
| beta | 1.0 (default) | 1.00 | 3/14 | 0.20 | 0.93 |
| beta | 2.0 | 0.82 | 6/14 | 0.30 | 1.00 |
| theta_s | 0.1 | 1.00 | 3/14 | 0.20 | 3.21 |
| theta_s | 0.2 | 1.00 | 3/14 | 0.20 | 2.36 |
| theta_s | 0.3 (default) | 1.00 | 3/14 | 0.20 | 0.93 |
| theta_s | 0.4 | 1.00 | 3/14 | 0.20 | 0.43 |
| theta_s | 0.5 | 1.00 | 3/14 | 0.20 | 0.43 |
