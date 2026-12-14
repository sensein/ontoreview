# Cross-domain and scientific interoperability

OntoReview 1.0.13. References: bundled term database (offline); default parameters (tau 0.5, rho_sub 0.8, gamma 0.8, k_max 3, N 10, beta 1, theta 0.5, theta_s 0.3).

## Known groups

| ontology | group | own domain | references | Align | Gen | CDI | CDI >= theta | CDI w/o upper | SI | SI without upper filter | covered domains |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| bfo | upper | 6.3 | 10 | 0.411 | 0.406 | 0.408 | no | 0.379 | 0 | 0 | – |
| dul | upper | 6.3 | 10 | 0.427 | 0.433 | 0.430 | no | 0.428 | 0 | 0 | – |
| gufo | upper | 6.3 | 10 | 0.218 | 0.483 | 0.300 | no | 0.261 | 0 | 0 | – |
| dcat | cross-domain | 1.2 | 10 | 0.491 | 0.364 | 0.418 | no | 0.418 | 0 | 0 | – |
| iao | cross-domain | 1.2 | 10 | 0.446 | 0.366 | 0.402 | no | 0.391 | 0 | 0 | – |
| prov | cross-domain | 1.2 | 10 | 0.298 | 0.258 | 0.276 | no | 0.276 | 0 | 0 | – |
| sosa | cross-domain | 1.2 | 8 | 0.175 | 0.366 | 0.237 | no | 0.237 | 0 | 0 | – |
| ssn | cross-domain | 1.2 | 10 | 0.471 | 0.454 | 0.463 | no | 0.463 | 0 | 0 | – |
| time | cross-domain | 1.2 | 10 | 0.233 | 0.332 | 0.274 | no | 0.260 | 0 | 0 | – |
| duo | domain-specific | 3.3 | 2 | 0.570 | 0.381 | 0.457 | no | 0.457 | 1 | 1 | 5.8 Media and communications |
| mf | domain-specific | 5.1 | 10 | 0.590 | 0.374 | 0.458 | no | 0.412 | 0 | 0 | – |
| obcs | domain-specific | 1.1 | 10 | 0.610 | 0.406 | 0.488 | no | 0.424 | 0 | 0 | – |
| ogms | domain-specific | 3.2 | 10 | 0.684 | 0.309 | 0.426 | no | 0.344 | 0 | 0 | – |
| saref | domain-specific | 2.2 | 10 | 0.340 | 0.370 | 0.354 | no | 0.354 | 0 | 0 | – |

| group | ontologies | mean Align | mean Gen | mean CDI | mean SI |
|---|---:|---:|---:|---:|---:|
| upper | 3 | 0.352 | 0.440 | 0.380 | 0.000 |
| cross-domain | 6 | 0.352 | 0.357 | 0.345 | 0.000 |
| domain-specific | 5 | 0.559 | 0.368 | 0.437 | 0.200 |

AUC, cross-domain vs domain-specific (probability that a cross-domain ontology scores higher; 0.5 = no separation):

| score | AUC |
|---|---:|
| align | 0.100 |
| gen | 0.300 |
| cdi | 0.200 |
| cdi_no_upper | 0.333 |
| si | 0.400 |

## Validation against independent references

**Expert ranking:** no complete column in `data/cdi_si/expert_ranking.csv` yet.

**Observed reuse, `reused_by_lov`:** fewer than 5 ontologies filled in `data/cdi_si/reuse.csv`.

**Observed reuse, `reused_by_ols`:** fewer than 5 ontologies filled in `data/cdi_si/reuse.csv`.

**Covered SI domains:** 1 in `data/cdi_si/si_domain_review.csv`; reviewed 0.
Changed evidence needs a fresh verdict. Superseded and retired rows are retained in the sheet and excluded from current metrics.


## Upper-level filter

Without the filter, upper-level reference ontologies are classified into a domain like any other, and correspondences to upper-level entities count.

Mean SI with the filter 0.07, without 0.07; ontologies whose SI changes: 0/14.

## Sensitivity (one parameter at a time)

| parameter | value | Kendall tau_b of CDI ranking vs default | CDI >= theta | AUC of CDI (cross vs domain) | mean SI |
|---|---:|---:|---:|---:|---:|
| tau | 0.3 | 0.89 | 0/14 | 0.17 | 0.50 |
| tau | 0.4 | 0.93 | 0/14 | 0.17 | 0.36 |
| tau | 0.5 (default) | 1.00 | 0/14 | 0.20 | 0.07 |
| tau | 0.6 | 0.78 | 0/14 | 0.30 | 0.07 |
| tau | 0.7 | 0.52 | 0/14 | 0.47 | 0.00 |
| rho_sub | 0.6 | 0.49 | 0/14 | 0.50 | 0.00 |
| rho_sub | 0.7 | 0.87 | 0/14 | 0.27 | 0.07 |
| rho_sub | 0.8 (default) | 1.00 | 0/14 | 0.20 | 0.07 |
| rho_sub | 0.9 | 0.87 | 1/14 | 0.13 | 0.50 |
| rho_sub | 1.0 | 0.82 | 2/14 | 0.13 | 0.71 |
| gamma | 0.6 | 0.52 | 0/14 | 0.47 | 0.00 |
| gamma | 0.7 | 0.89 | 0/14 | 0.27 | 0.07 |
| gamma | 0.8 (default) | 1.00 | 0/14 | 0.20 | 0.07 |
| gamma | 0.9 | 0.85 | 1/14 | 0.17 | 0.86 |
| gamma | 1.0 | 0.78 | 2/14 | 0.17 | 1.00 |
| k_max | 0 | 0.52 | 0/14 | 0.47 | 0.00 |
| k_max | 1 | 0.91 | 0/14 | 0.23 | 0.07 |
| k_max | 2 | 1.00 | 0/14 | 0.20 | 0.07 |
| k_max | 3 (default) | 1.00 | 0/14 | 0.20 | 0.07 |
| beta | 0.5 | 0.65 | 0/14 | 0.30 | 1.00 |
| beta | 1.0 (default) | 1.00 | 0/14 | 0.20 | 0.07 |
| beta | 2.0 | 0.78 | 4/14 | 0.10 | 0.07 |
| theta_s | 0.1 | 1.00 | 0/14 | 0.20 | 2.29 |
| theta_s | 0.2 | 1.00 | 0/14 | 0.20 | 1.14 |
| theta_s | 0.3 (default) | 1.00 | 0/14 | 0.20 | 0.07 |
| theta_s | 0.4 | 1.00 | 0/14 | 0.20 | 0.00 |
| theta_s | 0.5 | 1.00 | 0/14 | 0.20 | 0.00 |
