# Consistency of domain/range suggestions

OntoReview 1.0.13.

Each property is asked in separate runs (one process per run, different PYTHONHASHSEED). Counts are over properties answered in every run. *Same top-3* compares the ranked list; *Jaccard@3* ignores order. At least two completed runs are required. Run completion counts include failed answers; agreement only uses properties answered in every requested run. For the prompts-only row, only *same prompt* applies.

| model | ontology | side | runs | completion | properties | answered in all runs | same prompt | same top-1 | same top-3 | Jaccard@3 | hit@1 stable |
|---|---|---|---|---|---|---|---|---|---|---|---|
| prompts only (no model) | dcat | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | dcat | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | gufo | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | gufo | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | iao | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | iao | range | 3 | 3/3 complete | 8 | 8/8 (100%) | 8/8 (100%) | – | – | – | – |
| prompts only (no model) | org | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | org | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | prov | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | prov | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | saref | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | saref | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | time | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| prompts only (no model) | time | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | – | – | – | – |
| **prompts only (no model)** | **all** |  | 3 | 3/3 complete | 138 | 138/138 (100%) | 138/138 (100%) | – | – | – | – |
| claude-fable-5.2 | dcat | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| claude-fable-5.2 | dcat | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 9/10 (90%) | 0.96 | 10/10 (100%) |
| claude-fable-5.2 | gufo | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 6/10 (60%) | 0.84 | 10/10 (100%) |
| claude-fable-5.2 | gufo | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 8/10 (80%) | 0.96 | 10/10 (100%) |
| claude-fable-5.2 | iao | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 8/10 (80%) | 0.92 | 10/10 (100%) |
| claude-fable-5.2 | iao | range | 3 | 3/3 complete | 8 | 8/8 (100%) | 8/8 (100%) | 8/8 (100%) | 5/8 (62%) | 0.86 | 8/8 (100%) |
| claude-fable-5.2 | org | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| claude-fable-5.2 | org | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 9/10 (90%) | 0.97 | 10/10 (100%) |
| claude-fable-5.2 | prov | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| claude-fable-5.2 | prov | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 7/10 (70%) | 0.88 | 10/10 (100%) |
| claude-fable-5.2 | saref | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| claude-fable-5.2 | saref | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 9/10 (90%) | 0.97 | 10/10 (100%) |
| claude-fable-5.2 | time | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 8/10 (80%) | 0.96 | 10/10 (100%) |
| claude-fable-5.2 | time | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 8/10 (80%) | 0.94 | 10/10 (100%) |
| **claude-fable-5.2** | **all** |  | 3 | 3/3 complete | 138 | 138/138 (100%) | 138/138 (100%) | 138/138 (100%) | 117/138 (85%) | 0.95 | 138/138 (100%) |
| deepseek-v4.1-flash-1017 | dcat | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | dcat | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | gufo | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | gufo | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | iao | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | iao | range | 3 | 3/3 complete | 8 | 0/8 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | org | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | org | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | prov | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | prov | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | saref | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | saref | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | time | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| deepseek-v4.1-flash-1017 | time | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| **deepseek-v4.1-flash-1017** | **all** |  | 3 | 3/3 complete | 138 | 0/138 (0%) | – | – | – | – | – |
| gemini-4-neon | dcat | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | dcat | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | gufo | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | gufo | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | iao | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | iao | range | 3 | 3/3 complete | 8 | 0/8 (0%) | – | – | – | – | – |
| gemini-4-neon | org | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | org | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | prov | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | prov | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | saref | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | saref | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | time | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| gemini-4-neon | time | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| **gemini-4-neon** | **all** |  | 3 | 3/3 complete | 138 | 0/138 (0%) | – | – | – | – | – |
| gpt-6.3-astra | dcat | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | dcat | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | gufo | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | gufo | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | iao | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | iao | range | 3 | 3/3 complete | 8 | 8/8 (100%) | 8/8 (100%) | 7/8 (88%) | 7/8 (88%) | 0.91 | 8/8 (100%) |
| gpt-6.3-astra | org | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 9/10 (90%) | 0.97 | 10/10 (100%) |
| gpt-6.3-astra | org | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | prov | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | prov | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | saref | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | saref | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | time | domain | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| gpt-6.3-astra | time | range | 3 | 3/3 complete | 10 | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 10/10 (100%) | 1.00 | 10/10 (100%) |
| **gpt-6.3-astra** | **all** |  | 3 | 3/3 complete | 138 | 138/138 (100%) | 138/138 (100%) | 137/138 (99%) | 136/138 (99%) | 0.99 | 138/138 (100%) |
| mistral-large-4 | dcat | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | dcat | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | gufo | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | gufo | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | iao | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | iao | range | 3 | 3/3 complete | 8 | 0/8 (0%) | – | – | – | – | – |
| mistral-large-4 | org | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | org | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | prov | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | prov | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | saref | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | saref | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | time | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| mistral-large-4 | time | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| **mistral-large-4** | **all** |  | 3 | 3/3 complete | 138 | 0/138 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | dcat | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | dcat | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | gufo | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | gufo | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | iao | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | iao | range | 3 | 3/3 complete | 8 | 0/8 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | org | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | org | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | prov | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | prov | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | saref | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | saref | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | time | domain | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| qwen4-35b-a3b | time | range | 3 | 3/3 complete | 10 | 0/10 (0%) | – | – | – | – | – |
| **qwen4-35b-a3b** | **all** |  | 3 | 3/3 complete | 138 | 0/138 (0%) | – | – | – | – | – |
