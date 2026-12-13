# Definition dataset: duo

Original: `data/definition/original/duo.owl` · altered: `data/definition/altered/duo.ttl` · seed 42. 37 of 37 own classes with a definition were held out (own = IRI prefix http://purl.obolibrary.org/obo/DUO_). All their definition literals (skos:definition, IAO:0000115, prov:definition, prov:editorsDefinition, rdfs:comment) were removed; the gold text is the first of these present, in that order.

## Held-out definitions (37)

| class | label | parents (gold genus) | gold property | gold definition | literals removed |
|---|---|---|---|---|---|
| http://purl.obolibrary.org/obo/DUO_0000001 | data use permission | IAO_0000027 | IAO_0000115 | A data item that is used to indicate consent permissions for datasets and/or materials, and relates to the purposes for which datasets and/or material might be removed, stored or used. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000004 | no restriction | data use permission | IAO_0000115 | This data use permission indicates there is no restriction on use. | 3 |
| http://purl.obolibrary.org/obo/DUO_00000044 | population origins or ancestry research prohibited | data use modifier | IAO_0000115 | This data use modifier indicates use for purposes of population, origin, or ancestry research is prohibited. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000005 | obsolete general research use and clinical care | ObsoleteClass | IAO_0000115 | This data use limitation indicates that use is allowed for health/medical/biomedical purposes and other biological research, including the study of population origins or ancestry. | 3 |
| http://purl.obolibrary.org/obo/DUO_0000006 | health or medical or biomedical research | general research use | IAO_0000115 | This data use permission indicates that use is allowed for health/medical/biomedical purposes; does not include the study of population origins or ancestry. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000007 | disease specific research | health or medical or biomedical research | IAO_0000115 | This data use permission indicates that use is allowed provided it is related to the specified disease. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000011 | population origins or ancestry research only | data use permission | IAO_0000115 | This data use permission indicates that use of the data is limited to the study of population origins or ancestry. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000012 | research specific restrictions | data use modifier | IAO_0000115 | This data use modifier indicates that use is limited to studies of a certain research type. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000014 | obsolete research use only | ObsoleteClass | IAO_0000115 | This data use limitation indicates that use is limited to research purposes (e.g., does not include its use in clinical care). | 2 |
| http://purl.obolibrary.org/obo/DUO_0000015 | no general methods research | data use modifier | IAO_0000115 | This data use modifier indicates that use does not allow methods development research (e.g., development of software or algorithms). | 1 |
| http://purl.obolibrary.org/obo/DUO_0000016 | genetic studies only | data use modifier | IAO_0000115 | This data use modifier indicates that use is limited to genetic studies only (i.e., studies that include genotype research alone or both genotype and phenotype research, but not phenotype research exclusively) | 1 |
| http://purl.obolibrary.org/obo/DUO_0000017 | data use modifier | IAO_0000027 | IAO_0000115 | Data use modifiers indicate additional conditions for use. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000018 | not for profit, non commercial use only | data use modifier | IAO_0000115 | This data use modifier indicates that use of the data is limited to not-for-profit organizations and not-for-profit use, non-commercial use. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000019 | publication required | data use modifier | IAO_0000115 | This data use modifier indicates that requestor agrees to make results of studies using the data available to the larger scientific community. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000020 | collaboration required | data use modifier | IAO_0000115 | This data use modifier indicates that the requestor must agree to collaboration with the primary study investigator(s). | 2 |
| http://purl.obolibrary.org/obo/DUO_0000021 | ethics approval required | data use modifier | IAO_0000115 | This data use modifier indicates that the requestor must provide documentation of local IRB/ERB approval. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000022 | geographical restriction | data use modifier | IAO_0000115 | This data use modifier indicates that use is limited to within a specific geographic region. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000024 | publication moratorium | data use modifier | IAO_0000115 | This data use modifier indicates that requestor agrees not to publish results of studies until a specific date. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000025 | time limit on use | data use modifier | IAO_0000115 | This data use modifier indicates that use is approved for a specific number of months. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000026 | user specific restriction | data use modifier | IAO_0000115 | This data use modifier indicates that use is limited to use by approved users. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000027 | project specific restriction | data use modifier | IAO_0000115 | This data use modifier indicates that use is limited to use within an approved project. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000028 | institution specific restriction | data use modifier | IAO_0000115 | This data use modifier indicates that use is limited to use within an approved institution. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000029 | return to database or resource | data use modifier | IAO_0000115 | This data use modifier indicates that the requestor must return derived/enriched data to the database/resource. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000031 | method development | OBI_0000066 | IAO_0000115 | An investigation concerning development of methods, algorithms, software or analytical tools. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000032 | population research | OBI_0000066 | IAO_0000115 | An investigation concerning a specific population group. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000033 | ancestry research | OBI_0000066 | IAO_0000115 | An investigation concerning ancestry or population origins. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000034 | age category research | OBI_0000066 | IAO_0000115 | An investigation concerning specific age categories. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000035 | gender category research | OBI_0000066 | IAO_0000115 | An investigation concerning specific gender categories. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000036 | research control | OBI_0000066 | IAO_0000115 | An investigation concerning use of data as reference or control material. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000037 | biomedical research | OBI_0000066 | IAO_0000115 | An investigation concerning health, medical, or biomedical research. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000038 | genetic research | biomedical research | IAO_0000115 | Biomedical research concerning genetics (i.e., the study of genes, genetic variations and heredity). | 1 |
| http://purl.obolibrary.org/obo/DUO_0000039 | drug development research | biomedical research | IAO_0000115 | Biomedical research concerning drug development. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000040 | disease category research | biomedical research | IAO_0000115 | Biomedical research research concerning specific disease/s | 1 |
| http://purl.obolibrary.org/obo/DUO_0000042 | general research use | data use permission | IAO_0000115 | This data use permission indicates that use is allowed for general research use for any research purpose. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000043 | clinical care use | data use modifier | IAO_0000115 | This data use modifier indicates that use is allowed for clinical use and care. | 2 |
| http://purl.obolibrary.org/obo/DUO_0000045 | not for profit organisation use only | not for profit, non commercial use only | IAO_0000115 | This data use modifier indicates that use of the data is limited to not-for-profit organizations. | 1 |
| http://purl.obolibrary.org/obo/DUO_0000046 | non-commercial use only | not for profit, non commercial use only | IAO_0000115 | This data use modifier indicates that use of the data is limited to not-for-profit use. | 2 |
