# Domain/range dataset: time

Original: `data/domainrange/original/time.ttl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 20 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/time_domain.ttl`) (30)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/2006/time#after | after | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#dayOfWeek | day of week | object | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#days | days duration | datatype | Generalized duration description <http://www.w3.org/2006/time#GeneralDurationDescription> | http://www.w3.org/2006/time#GeneralDurationDescription | yes |
| http://www.w3.org/2006/time#hasBeginning | has beginning | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#hasDateTimeDescription | has Date-Time description | object | Date-time interval <http://www.w3.org/2006/time#DateTimeInterval> | http://www.w3.org/2006/time#DateTimeInterval | yes |
| http://www.w3.org/2006/time#hasEnd | has end | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#hasTemporalDuration | has temporal duration | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#hasXSDDuration | has XSD duration | datatype | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#hour | hour | datatype | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#inTemporalPosition | Temporal position | object | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#inTimePosition | Time position | object | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#inXSDDate | in XSD date | datatype | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#inXSDDateTimeStamp | in XSD Date-Time-Stamp | datatype | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#inXSDgYear | in XSD g-Year | datatype | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#inXSDgYearMonth | in XSD g-YearMonth | datatype | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#inside | has time instant inside | object | Time interval <http://www.w3.org/2006/time#Interval> | http://www.w3.org/2006/time#Interval | yes |
| http://www.w3.org/2006/time#intervalAfter | interval after | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalContains | interval contains | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalDisjoint | interval disjoint | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalFinishedBy | interval finished by | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalFinishes | interval finishes | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalMeets | interval meets | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalStartedBy | interval started by | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalStarts | interval starts | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#minute | minute | datatype | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#minutes | minutes | datatype | Generalized duration description <http://www.w3.org/2006/time#GeneralDurationDescription> | http://www.w3.org/2006/time#GeneralDurationDescription | yes |
| http://www.w3.org/2006/time#monthOfYear | month of year | object | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#numericDuration | Numeric value of temporal duration | datatype | Time duration <http://www.w3.org/2006/time#Duration> | http://www.w3.org/2006/time#Duration | yes |
| http://www.w3.org/2006/time#second | second | datatype | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#timeZone | in time zone | object | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |

## Held-out ranges (altered: `data/domainrange/altered/time_range.ttl`) (30)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/2006/time#after | after | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#before | before | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#hasDateTimeDescription | has Date-Time description | object | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#hasDuration | has duration | object | Time duration <http://www.w3.org/2006/time#Duration> | http://www.w3.org/2006/time#Duration | yes |
| http://www.w3.org/2006/time#hasTemporalDuration | has temporal duration | object | Temporal duration <http://www.w3.org/2006/time#TemporalDuration> | http://www.w3.org/2006/time#TemporalDuration | yes |
| http://www.w3.org/2006/time#hasTime | has time | object | Temporal entity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | yes |
| http://www.w3.org/2006/time#inDateTime | in date-time description | object | Generalized date-time description <http://www.w3.org/2006/time#GeneralDateTimeDescription> | http://www.w3.org/2006/time#GeneralDateTimeDescription | yes |
| http://www.w3.org/2006/time#inTemporalPosition | Temporal position | object | Temporal position <http://www.w3.org/2006/time#TemporalPosition> | http://www.w3.org/2006/time#TemporalPosition | yes |
| http://www.w3.org/2006/time#inTimePosition | Time position | object | Time position <http://www.w3.org/2006/time#TimePosition> | http://www.w3.org/2006/time#TimePosition | yes |
| http://www.w3.org/2006/time#inXSDDate | in XSD date | datatype | date <http://www.w3.org/2001/XMLSchema#date> | http://www.w3.org/2001/XMLSchema#date | yes |
| http://www.w3.org/2006/time#inside | has time instant inside | object | Time instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://www.w3.org/2006/time#intervalAfter | interval after | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalContains | interval contains | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalDuring | interval during | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalEquals | interval equals | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalFinishedBy | interval finished by | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalFinishes | interval finishes | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalIn | interval in | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalMetBy | interval met by | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalOverlaps | interval overlaps | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalStartedBy | interval started by | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#intervalStarts | interval starts | object | Proper interval <http://www.w3.org/2006/time#ProperInterval> | http://www.w3.org/2006/time#ProperInterval | yes |
| http://www.w3.org/2006/time#monthOfYear | month of year | object | Month of year <http://www.w3.org/2006/time#MonthOfYear> | http://www.w3.org/2006/time#MonthOfYear | yes |
| http://www.w3.org/2006/time#nominalPosition | Name of temporal position | datatype | string <http://www.w3.org/2001/XMLSchema#string> | http://www.w3.org/2001/XMLSchema#string | yes |
| http://www.w3.org/2006/time#numericDuration | Numeric value of temporal duration | datatype | decimal <http://www.w3.org/2001/XMLSchema#decimal> | http://www.w3.org/2001/XMLSchema#decimal | yes |
| http://www.w3.org/2006/time#seconds | seconds duration | datatype | decimal <http://www.w3.org/2001/XMLSchema#decimal> | http://www.w3.org/2001/XMLSchema#decimal | yes |
| http://www.w3.org/2006/time#timeZone | in time zone | object | Time Zone <http://www.w3.org/2006/time#TimeZone> | http://www.w3.org/2006/time#TimeZone | yes |
| http://www.w3.org/2006/time#unitType | temporal unit type | object | Temporal unit <http://www.w3.org/2006/time#TemporalUnit> | http://www.w3.org/2006/time#TemporalUnit | yes |
| http://www.w3.org/2006/time#weeks | weeks duration | datatype | decimal <http://www.w3.org/2001/XMLSchema#decimal> | http://www.w3.org/2001/XMLSchema#decimal | yes |
| http://www.w3.org/2006/time#years | years duration | datatype | decimal <http://www.w3.org/2001/XMLSchema#decimal> | http://www.w3.org/2001/XMLSchema#decimal | yes |
