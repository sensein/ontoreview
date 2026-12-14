# AI-assisted repair

OntoReview 1.0.13.

## Definitions

Semantic similarity: cosine of `sentence-transformers/all-mpnet-base-v2` embeddings between the generated and the gold definition (1 = same meaning). **≥ 0.90** is the share of answered terms at or above the threshold; the next columns show how the rest are distributed.

| model | ontology | n | answered | genus–differentia form | gold parent in head | similarity (mean) | ≥ 0.90 | 0.80–0.90 | 0.70–0.80 | < 0.70 | ROUGE-L | token F1 | s/term |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5.2 | duo | 37 | 100% | 100% | 70% | 0.75 | 11% | 32% | 27% | 30% | 0.45 | 0.52 | 6.7 |
| claude-fable-5.2 | gufo | 49 | 100% | 100% | 55% | 0.57 | 0% | 2% | 4% | 94% | 0.20 | 0.19 | 6.6 |
| claude-fable-5.2 | iao | 50 | 100% | 100% | 100% | 0.74 | 8% | 26% | 30% | 36% | 0.45 | 0.43 | 6.0 |
| claude-fable-5.2 | ogms | 50 | 100% | 100% | 100% | 0.75 | 18% | 30% | 28% | 24% | 0.36 | 0.35 | 6.3 |
| claude-fable-5.2 | org | 9 | 100% | 100% | 100% | 0.66 | 0% | 11% | 33% | 56% | 0.31 | 0.33 | 6.5 |
| claude-fable-5.2 | prov | 30 | 100% | 100% | 61% | 0.62 | 3% | 7% | 13% | 77% | 0.51 | 0.57 | 6.0 |
| claude-fable-5.2 | saref | 29 | 100% | 100% | 100% | 0.60 | 0% | 7% | 14% | 79% | 0.25 | 0.22 | 6.8 |
| claude-fable-5.2 | time | 18 | 100% | 100% | 93% | 0.74 | 11% | 22% | 17% | 50% | 0.41 | 0.45 | 6.3 |
| claude-fable-5.2 | **all** | 272 | 100% | 100% | 82% | 0.68 | 7% | 18% | 20% | 54% | 0.37 | 0.38 | 6.4 |
| deepseek-v4.1-flash-1017 | duo | 37 | 100% | 100% | 70% | 0.68 | 0% | 14% | 51% | 35% | 0.36 | 0.41 | 2.1 |
| deepseek-v4.1-flash-1017 | gufo | 49 | 100% | 100% | 70% | 0.56 | 0% | 0% | 4% | 96% | 0.15 | 0.14 | 3.4 |
| deepseek-v4.1-flash-1017 | iao | 50 | 100% | 100% | 100% | 0.72 | 4% | 24% | 30% | 42% | 0.37 | 0.35 | 2.1 |
| deepseek-v4.1-flash-1017 | ogms | 50 | 100% | 100% | 100% | 0.72 | 2% | 36% | 30% | 32% | 0.31 | 0.28 | 2.4 |
| deepseek-v4.1-flash-1017 | org | 9 | 100% | 100% | 100% | 0.61 | 0% | 0% | 33% | 67% | 0.19 | 0.17 | 2.8 |
| deepseek-v4.1-flash-1017 | prov | 30 | 100% | 100% | 70% | 0.60 | 0% | 3% | 10% | 87% | 0.34 | 0.33 | 2.8 |
| deepseek-v4.1-flash-1017 | saref | 29 | 100% | 100% | 100% | 0.56 | 0% | 3% | 14% | 83% | 0.18 | 0.13 | 4.2 |
| deepseek-v4.1-flash-1017 | time | 18 | 100% | 100% | 86% | 0.68 | 0% | 17% | 33% | 50% | 0.24 | 0.28 | 2.9 |
| deepseek-v4.1-flash-1017 | **all** | 272 | 100% | 100% | 86% | 0.65 | 1% | 15% | 25% | 60% | 0.28 | 0.27 | 2.8 |
| gemini-4-neon | duo | 37 | 100% | 97% | 70% | 0.68 | 5% | 19% | 30% | 46% | 0.37 | 0.39 | 14.1 |
| gemini-4-neon | gufo | 49 | 100% | 100% | 60% | 0.57 | 0% | 0% | 8% | 92% | 0.21 | 0.19 | 14.9 |
| gemini-4-neon | iao | 50 | 100% | 98% | 100% | 0.71 | 8% | 16% | 28% | 48% | 0.40 | 0.36 | 12.3 |
| gemini-4-neon | ogms | 50 | 100% | 100% | 100% | 0.73 | 6% | 36% | 24% | 34% | 0.35 | 0.31 | 14.1 |
| gemini-4-neon | org | 9 | 100% | 100% | 100% | 0.64 | 0% | 22% | 11% | 67% | 0.19 | 0.18 | 13.4 |
| gemini-4-neon | prov | 30 | 100% | 100% | 70% | 0.62 | 0% | 3% | 20% | 77% | 0.45 | 0.47 | 12.8 |
| gemini-4-neon | saref | 29 | 100% | 100% | 100% | 0.61 | 7% | 3% | 14% | 76% | 0.27 | 0.26 | 16.1 |
| gemini-4-neon | time | 18 | 100% | 100% | 93% | 0.76 | 22% | 17% | 28% | 33% | 0.46 | 0.50 | 16.3 |
| gemini-4-neon | **all** | 272 | 100% | 99% | 84% | 0.67 | 6% | 15% | 21% | 59% | 0.34 | 0.33 | 14.1 |
| gpt-6.3-astra | duo | 37 | 100% | 100% | 62% | 0.68 | 0% | 14% | 41% | 46% | 0.35 | 0.38 | 3.4 |
| gpt-6.3-astra | gufo | 49 | 100% | 100% | 57% | 0.54 | 0% | 4% | 0% | 96% | 0.15 | 0.13 | 3.3 |
| gpt-6.3-astra | iao | 50 | 100% | 100% | 96% | 0.71 | 6% | 18% | 36% | 40% | 0.37 | 0.32 | 3.1 |
| gpt-6.3-astra | ogms | 50 | 100% | 100% | 100% | 0.72 | 8% | 22% | 38% | 32% | 0.33 | 0.30 | 3.5 |
| gpt-6.3-astra | org | 9 | 100% | 100% | 100% | 0.63 | 0% | 11% | 22% | 67% | 0.19 | 0.18 | 4.3 |
| gpt-6.3-astra | prov | 30 | 100% | 100% | 57% | 0.62 | 0% | 3% | 17% | 80% | 0.34 | 0.36 | 3.6 |
| gpt-6.3-astra | saref | 29 | 100% | 100% | 100% | 0.59 | 3% | 3% | 10% | 83% | 0.24 | 0.19 | 4.0 |
| gpt-6.3-astra | time | 18 | 100% | 100% | 86% | 0.74 | 11% | 22% | 44% | 22% | 0.35 | 0.35 | 3.8 |
| gpt-6.3-astra | **all** | 272 | 100% | 100% | 80% | 0.65 | 4% | 12% | 26% | 58% | 0.30 | 0.28 | 3.5 |
| mistral-large-4 | duo | 37 | 100% | 100% | 65% | 0.68 | 0% | 14% | 46% | 41% | 0.37 | 0.41 | 19.3 |
| mistral-large-4 | gufo | 49 | 100% | 100% | 87% | 0.57 | 0% | 0% | 8% | 92% | 0.16 | 0.14 | 25.3 |
| mistral-large-4 | iao | 50 | 100% | 100% | 100% | 0.73 | 4% | 28% | 32% | 36% | 0.40 | 0.37 | 15.5 |
| mistral-large-4 | ogms | 50 | 100% | 100% | 100% | 0.73 | 6% | 28% | 30% | 36% | 0.34 | 0.31 | 17.7 |
| mistral-large-4 | org | 1 | 100% | 100% | 100% | 0.60 | 0% | 0% | 0% | 100% | 0.12 | 0.10 | 15.3 |
| mistral-large-4 | prov | 0 | — | — | — | — | — | — | — | — | nan | nan | nan |
| mistral-large-4 | saref | 0 | — | — | — | — | — | — | — | — | nan | nan | nan |
| mistral-large-4 | time | 0 | — | — | — | — | — | — | — | — | nan | nan | nan |
| mistral-large-4 | **all** | 187 | 100% | 100% | 90% | 0.68 | 3% | 18% | 28% | 52% | 0.31 | 0.30 | 19.4 |
| qwen4-35b-a3b | duo | 37 | 100% | 100% | 68% | 0.66 | 3% | 3% | 38% | 57% | 0.30 | 0.34 | 14.8 |
| qwen4-35b-a3b | gufo | 49 | 100% | 100% | 70% | 0.57 | 0% | 0% | 2% | 98% | 0.16 | 0.13 | 11.0 |
| qwen4-35b-a3b | iao | 50 | 100% | 100% | 100% | 0.70 | 0% | 22% | 32% | 46% | 0.29 | 0.28 | 13.2 |
| qwen4-35b-a3b | ogms | 50 | 100% | 100% | 100% | 0.69 | 2% | 26% | 32% | 40% | 0.27 | 0.23 | 4.8 |
| qwen4-35b-a3b | org | 9 | 100% | 100% | 100% | 0.57 | 0% | 0% | 22% | 78% | 0.19 | 0.13 | 3.6 |
| qwen4-35b-a3b | prov | 30 | 100% | 100% | 91% | 0.57 | 0% | 3% | 13% | 83% | 0.28 | 0.27 | 4.1 |
| qwen4-35b-a3b | saref | 29 | 100% | 100% | 100% | 0.54 | 0% | 3% | 10% | 86% | 0.18 | 0.10 | 6.4 |
| qwen4-35b-a3b | time | 18 | 100% | 100% | 86% | 0.63 | 0% | 6% | 33% | 61% | 0.21 | 0.22 | 6.3 |
| qwen4-35b-a3b | **all** | 272 | 100% | 100% | 87% | 0.63 | 1% | 10% | 23% | 66% | 0.24 | 0.22 | 9.0 |

## Domains and ranges (with the property's definition)

| model | ontology | which | n | answered | hit@1 | hit@3 | hit@3 (gold shown) | gold not shown | hit@3 (gold not shown) | s/item |
|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5.2 | dcat | domain | 17 | 100% | 100% | 100% | 100% | 0 | — | 2.6 |
| claude-fable-5.2 | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 3.0 |
| claude-fable-5.2 | gufo | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.7 |
| claude-fable-5.2 | gufo | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.2 |
| claude-fable-5.2 | iao | domain | 12 | 100% | 83% | 100% | 100% | 0 | — | 4.4 |
| claude-fable-5.2 | iao | range | 8 | 100% | 75% | 88% | 100% | 1 | 0% | 4.8 |
| claude-fable-5.2 | org | domain | 25 | 100% | 96% | 100% | 100% | 0 | — | 3.0 |
| claude-fable-5.2 | org | range | 24 | 100% | 96% | 100% | 100% | 0 | — | 3.0 |
| claude-fable-5.2 | prov | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.3 |
| claude-fable-5.2 | prov | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.0 |
| claude-fable-5.2 | saref | domain | 30 | 100% | 93% | 97% | 97% | 0 | — | 3.1 |
| claude-fable-5.2 | saref | range | 30 | 100% | 93% | 93% | 97% | 1 | 0% | 3.5 |
| claude-fable-5.2 | time | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.5 |
| claude-fable-5.2 | time | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.5 |
| claude-fable-5.2 | **all** | domain | 174 | 100% | 97% | 99% | 99% | 0 | — | 3.3 |
| claude-fable-5.2 | **all** | range | 163 | 100% | 97% | 98% | 99% | 2 | 0% | 3.3 |
| deepseek-v4.1-flash-1017 | dcat | domain | 17 | 100% | 100% | 100% | 100% | 0 | — | 1.6 |
| deepseek-v4.1-flash-1017 | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 1.6 |
| deepseek-v4.1-flash-1017 | gufo | domain | 30 | 100% | 93% | 97% | 97% | 0 | — | 4.7 |
| deepseek-v4.1-flash-1017 | gufo | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.0 |
| deepseek-v4.1-flash-1017 | iao | domain | 12 | 100% | 83% | 83% | 83% | 0 | — | 7.5 |
| deepseek-v4.1-flash-1017 | iao | range | 8 | 100% | 62% | 62% | 71% | 1 | 0% | 7.7 |
| deepseek-v4.1-flash-1017 | org | domain | 25 | 100% | 96% | 96% | 96% | 0 | — | 2.2 |
| deepseek-v4.1-flash-1017 | org | range | 24 | 100% | 96% | 96% | 96% | 0 | — | 1.7 |
| deepseek-v4.1-flash-1017 | prov | domain | 30 | 100% | 93% | 93% | 93% | 0 | — | 10.3 |
| deepseek-v4.1-flash-1017 | prov | range | 30 | 100% | 97% | 97% | 97% | 0 | — | 1.8 |
| deepseek-v4.1-flash-1017 | saref | domain | 30 | 100% | 93% | 93% | 93% | 0 | — | 2.9 |
| deepseek-v4.1-flash-1017 | saref | range | 30 | 100% | 87% | 87% | 90% | 1 | 0% | 2.4 |
| deepseek-v4.1-flash-1017 | time | domain | 30 | 100% | 80% | 83% | 83% | 0 | — | 16.3 |
| deepseek-v4.1-flash-1017 | time | range | 30 | 100% | 90% | 93% | 93% | 0 | — | 5.8 |
| deepseek-v4.1-flash-1017 | **all** | domain | 174 | 100% | 91% | 93% | 93% | 0 | — | 6.9 |
| deepseek-v4.1-flash-1017 | **all** | range | 163 | 100% | 93% | 93% | 94% | 2 | 0% | 2.9 |
| gemini-4-neon | dcat | domain | 5 | 100% | 100% | 100% | 100% | 0 | — | 9.4 |
| gemini-4-neon | dcat | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | gufo | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | gufo | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | iao | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | iao | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | org | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | org | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | prov | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | prov | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | saref | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | saref | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | time | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | time | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | **all** | domain | 5 | 100% | 100% | 100% | 100% | 0 | — | 9.4 |
| gpt-6.3-astra | dcat | domain | 17 | 100% | 100% | 100% | 100% | 0 | — | 2.2 |
| gpt-6.3-astra | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 2.4 |
| gpt-6.3-astra | gufo | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.2 |
| gpt-6.3-astra | gufo | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.4 |
| gpt-6.3-astra | iao | domain | 12 | 100% | 92% | 100% | 100% | 0 | — | 2.5 |
| gpt-6.3-astra | iao | range | 8 | 100% | 62% | 75% | 86% | 1 | 0% | 2.5 |
| gpt-6.3-astra | org | domain | 25 | 100% | 96% | 96% | 96% | 0 | — | 2.2 |
| gpt-6.3-astra | org | range | 24 | 100% | 100% | 100% | 100% | 0 | — | 2.3 |
| gpt-6.3-astra | prov | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.3 |
| gpt-6.3-astra | prov | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.1 |
| gpt-6.3-astra | saref | domain | 30 | 100% | 93% | 93% | 93% | 0 | — | 2.1 |
| gpt-6.3-astra | saref | range | 30 | 100% | 90% | 93% | 97% | 1 | 0% | 2.3 |
| gpt-6.3-astra | time | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.5 |
| gpt-6.3-astra | time | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.4 |
| gpt-6.3-astra | **all** | domain | 174 | 100% | 98% | 98% | 98% | 0 | — | 2.3 |
| gpt-6.3-astra | **all** | range | 163 | 100% | 96% | 98% | 99% | 2 | 0% | 2.3 |
| mistral-large-4 | dcat | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | dcat | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | gufo | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | gufo | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | iao | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | iao | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | org | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | org | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | prov | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | prov | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | saref | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | saref | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | time | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | time | range | 0 | — | — | — | — | 0 | — | nan |
| qwen4-35b-a3b | dcat | domain | 17 | 94% | 88% | 88% | 88% | 0 | — | 2.7 |
| qwen4-35b-a3b | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 4.6 |
| qwen4-35b-a3b | gufo | domain | 30 | 100% | 87% | 93% | 93% | 0 | — | 4.7 |
| qwen4-35b-a3b | gufo | range | 30 | 100% | 90% | 100% | 100% | 0 | — | 6.0 |
| qwen4-35b-a3b | iao | domain | 12 | 100% | 83% | 100% | 100% | 0 | — | 28.5 |
| qwen4-35b-a3b | iao | range | 8 | 100% | 50% | 62% | 71% | 1 | 0% | 106.9 |
| qwen4-35b-a3b | org | domain | 25 | 100% | 96% | 100% | 100% | 0 | — | 5.3 |
| qwen4-35b-a3b | org | range | 24 | 100% | 96% | 100% | 100% | 0 | — | 3.9 |
| qwen4-35b-a3b | prov | domain | 30 | 100% | 83% | 93% | 93% | 0 | — | 28.3 |
| qwen4-35b-a3b | prov | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 8.5 |
| qwen4-35b-a3b | saref | domain | 30 | 100% | 93% | 97% | 97% | 0 | — | 9.1 |
| qwen4-35b-a3b | saref | range | 30 | 100% | 90% | 90% | 93% | 1 | 0% | 6.1 |
| qwen4-35b-a3b | time | domain | 30 | 100% | 60% | 93% | 93% | 0 | — | 23.2 |
| qwen4-35b-a3b | time | range | 30 | 100% | 93% | 100% | 100% | 0 | — | 17.8 |
| qwen4-35b-a3b | **all** | domain | 174 | 99% | 84% | 95% | 95% | 0 | — | 14.3 |
| qwen4-35b-a3b | **all** | range | 163 | 100% | 92% | 96% | 98% | 2 | 0% | 13.2 |
| ranking-only (no model) | dcat | domain | 17 | 100% | 76% | 94% | 94% | 0 | — | 0.0 |
| ranking-only (no model) | dcat | range | 11 | 100% | 27% | 82% | 82% | 0 | — | 0.0 |
| ranking-only (no model) | gufo | domain | 30 | 100% | 67% | 93% | 93% | 0 | — | 0.0 |
| ranking-only (no model) | gufo | range | 30 | 100% | 50% | 80% | 80% | 0 | — | 0.0 |
| ranking-only (no model) | iao | domain | 12 | 100% | 67% | 83% | 83% | 0 | — | 0.0 |
| ranking-only (no model) | iao | range | 8 | 100% | 12% | 25% | 29% | 1 | 0% | 0.0 |
| ranking-only (no model) | org | domain | 25 | 100% | 32% | 92% | 92% | 0 | — | 0.0 |
| ranking-only (no model) | org | range | 24 | 100% | 29% | 92% | 92% | 0 | — | 0.0 |
| ranking-only (no model) | prov | domain | 30 | 100% | 60% | 80% | 80% | 0 | — | 0.0 |
| ranking-only (no model) | prov | range | 30 | 100% | 33% | 73% | 73% | 0 | — | 0.0 |
| ranking-only (no model) | saref | domain | 30 | 100% | 33% | 63% | 63% | 0 | — | 0.0 |
| ranking-only (no model) | saref | range | 30 | 100% | 30% | 50% | 52% | 1 | 0% | 0.0 |
| ranking-only (no model) | time | domain | 30 | 100% | 40% | 67% | 67% | 0 | — | 0.0 |
| ranking-only (no model) | time | range | 30 | 100% | 53% | 77% | 77% | 0 | — | 0.0 |
| ranking-only (no model) | **all** | domain | 174 | 100% | 51% | 80% | 80% | 0 | — | 0.0 |
| ranking-only (no model) | **all** | range | 163 | 100% | 37% | 72% | 73% | 2 | 0% | 0.0 |

## Domains and ranges (without the property's definition)

| model | ontology | which | n | answered | hit@1 | hit@3 | hit@3 (gold shown) | gold not shown | hit@3 (gold not shown) | s/item |
|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5.2 | dcat | domain | 17 | 100% | 100% | 100% | 100% | 0 | — | 3.3 |
| claude-fable-5.2 | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 3.0 |
| claude-fable-5.2 | gufo | domain | 30 | 100% | 90% | 97% | 97% | 0 | — | 5.3 |
| claude-fable-5.2 | gufo | range | 30 | 100% | 97% | 100% | 100% | 0 | — | 4.7 |
| claude-fable-5.2 | iao | domain | 12 | 100% | 67% | 75% | 100% | 3 | 0% | 5.9 |
| claude-fable-5.2 | iao | range | 8 | 100% | 62% | 75% | 100% | 2 | 0% | 5.3 |
| claude-fable-5.2 | org | domain | 25 | 100% | 96% | 100% | 100% | 0 | — | 3.6 |
| claude-fable-5.2 | org | range | 24 | 100% | 96% | 100% | 100% | 0 | — | 3.9 |
| claude-fable-5.2 | prov | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.2 |
| claude-fable-5.2 | prov | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.1 |
| claude-fable-5.2 | saref | domain | 30 | 100% | 80% | 83% | 86% | 1 | 0% | 6.2 |
| claude-fable-5.2 | saref | range | 30 | 97% | 80% | 83% | 89% | 2 | 0% | 4.7 |
| claude-fable-5.2 | time | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 4.5 |
| claude-fable-5.2 | time | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 3.9 |
| claude-fable-5.2 | **all** | domain | 174 | 100% | 92% | 95% | 97% | 4 | 0% | 4.5 |
| claude-fable-5.2 | **all** | range | 163 | 99% | 93% | 96% | 98% | 4 | 0% | 4.1 |
| deepseek-v4.1-flash-1017 | dcat | domain | 17 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | dcat | range | 11 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | gufo | domain | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | gufo | range | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | iao | domain | 12 | 0% | 0% | 0% | 0% | 3 | 0% | 0.2 |
| deepseek-v4.1-flash-1017 | iao | range | 8 | 0% | 0% | 0% | 0% | 2 | 0% | 0.2 |
| deepseek-v4.1-flash-1017 | org | domain | 25 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | org | range | 24 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | prov | domain | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | prov | range | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | saref | domain | 30 | 0% | 0% | 0% | 0% | 1 | 0% | 0.2 |
| deepseek-v4.1-flash-1017 | saref | range | 30 | 0% | 0% | 0% | 0% | 2 | 0% | 0.2 |
| deepseek-v4.1-flash-1017 | time | domain | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | time | range | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| deepseek-v4.1-flash-1017 | **all** | domain | 174 | 0% | 0% | 0% | 0% | 4 | 0% | 0.2 |
| deepseek-v4.1-flash-1017 | **all** | range | 163 | 0% | 0% | 0% | 0% | 4 | 0% | 0.2 |
| gemini-4-neon | dcat | domain | 17 | 100% | 100% | 100% | 100% | 0 | — | 10.4 |
| gemini-4-neon | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 9.8 |
| gemini-4-neon | gufo | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 10.7 |
| gemini-4-neon | gufo | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 9.9 |
| gemini-4-neon | iao | domain | 12 | 100% | 67% | 75% | 100% | 3 | 0% | 24.0 |
| gemini-4-neon | iao | range | 8 | 100% | 62% | 75% | 100% | 2 | 0% | 24.5 |
| gemini-4-neon | org | domain | 25 | 100% | 100% | 100% | 100% | 0 | — | 8.5 |
| gemini-4-neon | org | range | 24 | 100% | 100% | 100% | 100% | 0 | — | 8.4 |
| gemini-4-neon | prov | domain | 2 | 100% | 100% | 100% | 100% | 0 | — | 13.5 |
| gemini-4-neon | prov | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | saref | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | saref | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | time | domain | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | time | range | 0 | — | — | — | — | 0 | — | nan |
| gemini-4-neon | **all** | domain | 86 | 100% | 95% | 97% | 100% | 3 | 0% | 11.9 |
| gemini-4-neon | **all** | range | 73 | 100% | 96% | 97% | 100% | 2 | 0% | 11.0 |
| gpt-6.3-astra | dcat | domain | 17 | 100% | 100% | 100% | 100% | 0 | — | 1.9 |
| gpt-6.3-astra | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 2.0 |
| gpt-6.3-astra | gufo | domain | 30 | 100% | 93% | 100% | 100% | 0 | — | 2.8 |
| gpt-6.3-astra | gufo | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.1 |
| gpt-6.3-astra | iao | domain | 12 | 100% | 67% | 75% | 100% | 3 | 0% | 2.6 |
| gpt-6.3-astra | iao | range | 8 | 100% | 50% | 62% | 83% | 2 | 0% | 2.5 |
| gpt-6.3-astra | org | domain | 25 | 100% | 100% | 100% | 100% | 0 | — | 2.1 |
| gpt-6.3-astra | org | range | 24 | 100% | 100% | 100% | 100% | 0 | — | 2.1 |
| gpt-6.3-astra | prov | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.0 |
| gpt-6.3-astra | prov | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 1.8 |
| gpt-6.3-astra | saref | domain | 30 | 97% | 87% | 90% | 93% | 1 | 0% | 2.5 |
| gpt-6.3-astra | saref | range | 30 | 97% | 87% | 87% | 93% | 2 | 0% | 2.4 |
| gpt-6.3-astra | time | domain | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.0 |
| gpt-6.3-astra | time | range | 30 | 100% | 100% | 100% | 100% | 0 | — | 2.2 |
| gpt-6.3-astra | **all** | domain | 174 | 99% | 94% | 97% | 99% | 4 | 0% | 2.3 |
| gpt-6.3-astra | **all** | range | 163 | 99% | 95% | 96% | 98% | 4 | 0% | 2.1 |
| mistral-large-4 | dcat | domain | 17 | 100% | 82% | 82% | 82% | 0 | — | 16.2 |
| mistral-large-4 | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 13.7 |
| mistral-large-4 | gufo | domain | 12 | 100% | 25% | 25% | 25% | 0 | — | 34.1 |
| mistral-large-4 | gufo | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | iao | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | iao | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | org | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | org | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | prov | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | prov | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | saref | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | saref | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | time | domain | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | time | range | 0 | — | — | — | — | 0 | — | nan |
| mistral-large-4 | **all** | domain | 29 | 100% | 59% | 59% | 59% | 0 | — | 23.6 |
| mistral-large-4 | **all** | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 13.7 |
| qwen4-35b-a3b | dcat | domain | 17 | 100% | 82% | 88% | 88% | 0 | — | 4.7 |
| qwen4-35b-a3b | dcat | range | 11 | 100% | 100% | 100% | 100% | 0 | — | 4.6 |
| qwen4-35b-a3b | gufo | domain | 30 | 13% | 7% | 7% | 7% | 0 | — | 13.3 |
| qwen4-35b-a3b | gufo | range | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | iao | domain | 12 | 0% | 0% | 0% | 0% | 3 | 0% | 0.2 |
| qwen4-35b-a3b | iao | range | 8 | 0% | 0% | 0% | 0% | 2 | 0% | 0.2 |
| qwen4-35b-a3b | org | domain | 25 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | org | range | 24 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | prov | domain | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | prov | range | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | saref | domain | 30 | 0% | 0% | 0% | 0% | 1 | 0% | 0.2 |
| qwen4-35b-a3b | saref | range | 30 | 0% | 0% | 0% | 0% | 2 | 0% | 0.2 |
| qwen4-35b-a3b | time | domain | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | time | range | 30 | 0% | 0% | 0% | 0% | 0 | — | 0.2 |
| qwen4-35b-a3b | **all** | domain | 174 | 12% | 9% | 10% | 10% | 4 | 0% | 2.9 |
| qwen4-35b-a3b | **all** | range | 163 | 7% | 7% | 7% | 7% | 4 | 0% | 0.5 |
| ranking-only (no model) | dcat | domain | 17 | 100% | 24% | 53% | 53% | 0 | — | 0.0 |
| ranking-only (no model) | dcat | range | 11 | 100% | 73% | 73% | 73% | 0 | — | 0.0 |
| ranking-only (no model) | gufo | domain | 30 | 100% | 0% | 0% | 0% | 0 | — | 0.0 |
| ranking-only (no model) | gufo | range | 30 | 100% | 0% | 3% | 3% | 0 | — | 0.0 |
| ranking-only (no model) | iao | domain | 12 | 100% | 25% | 50% | 67% | 3 | 0% | 0.0 |
| ranking-only (no model) | iao | range | 8 | 100% | 25% | 25% | 33% | 2 | 0% | 0.0 |
| ranking-only (no model) | org | domain | 25 | 100% | 16% | 28% | 28% | 0 | — | 0.0 |
| ranking-only (no model) | org | range | 24 | 100% | 38% | 54% | 54% | 0 | — | 0.0 |
| ranking-only (no model) | prov | domain | 30 | 100% | 30% | 37% | 37% | 0 | — | 0.0 |
| ranking-only (no model) | prov | range | 30 | 100% | 23% | 30% | 30% | 0 | — | 0.0 |
| ranking-only (no model) | saref | domain | 30 | 100% | 23% | 43% | 45% | 1 | 0% | 0.0 |
| ranking-only (no model) | saref | range | 30 | 100% | 27% | 50% | 54% | 2 | 0% | 0.0 |
| ranking-only (no model) | time | domain | 30 | 100% | 0% | 33% | 33% | 0 | — | 0.0 |
| ranking-only (no model) | time | range | 30 | 100% | 27% | 70% | 70% | 0 | — | 0.0 |
| ranking-only (no model) | **all** | domain | 174 | 100% | 16% | 32% | 33% | 4 | 0% | 0.0 |
| ranking-only (no model) | **all** | range | 163 | 100% | 26% | 42% | 43% | 4 | 0% | 0.0 |
