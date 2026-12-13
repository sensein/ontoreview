# Same-suggestion dataset: time

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/time.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/time_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/2006/time#after | after | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | yes |
| http://www.w3.org/2006/time#hour | hour | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | yes |
| http://www.w3.org/2006/time#inXSDgYear | in XSD g-Year | Time instant <http://www.w3.org/2006/time#Instant> | yes |
| http://www.w3.org/2006/time#intervalAfter | interval after | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#intervalFinishedBy | interval finished by | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#intervalFinishes | interval finishes | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#intervalMeets | interval meets | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#intervalStarts | interval starts | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#numericDuration | Numeric value of temporal duration | Time duration <http://www.w3.org/2006/time#Duration> | yes |
| http://www.w3.org/2006/time#timeZone | in time zone | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/time_range.ttl`) (10)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/2006/time#hasDateTimeDescription | has Date-Time description | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | yes |
| http://www.w3.org/2006/time#hasDuration | has duration | Time duration <http://www.w3.org/2006/time#Duration> | yes |
| http://www.w3.org/2006/time#inTemporalPosition | Temporal position | Temporal position <http://www.w3.org/2006/time#TemporalPosition> | yes |
| http://www.w3.org/2006/time#inTimePosition | Time position | Time position <http://www.w3.org/2006/time#TimePosition> | yes |
| http://www.w3.org/2006/time#intervalContains | interval contains | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#intervalDuring | interval during | Proper interval <http://www.w3.org/2006/time#ProperInterval> | yes |
| http://www.w3.org/2006/time#monthOfYear | month of year | Month of year <http://www.w3.org/2006/time#MonthOfYear> | yes |
| http://www.w3.org/2006/time#numericDuration | Numeric value of temporal duration | decimal <http://www.w3.org/2001/XMLSchema#decimal> | yes |
| http://www.w3.org/2006/time#timeZone | in time zone | Time Zone <http://www.w3.org/2006/time#TimeZone> | yes |
| http://www.w3.org/2006/time#weeks | weeks duration | decimal <http://www.w3.org/2001/XMLSchema#decimal> | yes |
