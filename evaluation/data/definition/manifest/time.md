# Definition dataset: time

Original: `data/definition/original/time.ttl` · altered: `data/definition/altered/time.ttl` · seed 42. 18 of 18 own classes with a definition were held out (own = ontology namespace). All their definition literals (skos:definition, IAO:0000115, prov:definition, prov:editorsDefinition, rdfs:comment) were removed; the gold text is the first of these present, in that order.

## Held-out definitions (18)

| class | label | parents (gold genus) | gold property | gold definition | literals removed |
|---|---|---|---|---|---|
| http://www.w3.org/2006/time#DateTimeDescription | Date-Time description | Generalized date-time description | skos:definition | Description of date and time structured with separate values for the various elements of a calendar-clock system. The temporal reference system is fixed to Gregorian Calendar, and the range of year, month, day properties restricted to corresponding XML Schema types xsd:gYear, xsd:gMonth and xsd:gDay, respectively. | 4 |
| http://www.w3.org/2006/time#DateTimeInterval | Date-time interval | Proper interval | skos:definition | DateTimeInterval is a subclass of ProperInterval, defined using the multi-element DateTimeDescription. | 4 |
| http://www.w3.org/2006/time#DayOfWeek | Day of week | Thing | skos:definition | The day of week | 4 |
| http://www.w3.org/2006/time#Duration | Time duration | Temporal duration | skos:definition | Duration of a temporal extent expressed as a number scaled by a temporal unit | 4 |
| http://www.w3.org/2006/time#DurationDescription | Duration description | Generalized duration description | skos:definition | Description of temporal extent structured with separate values for the various elements of a calendar-clock system. The temporal reference system is fixed to Gregorian Calendar, and the range of each of the numeric properties is restricted to xsd:decimal | 4 |
| http://www.w3.org/2006/time#GeneralDateTimeDescription | Generalized date-time description | Temporal position | skos:definition | Description of date and time structured with separate values for the various elements of a calendar-clock system | 4 |
| http://www.w3.org/2006/time#GeneralDurationDescription | Generalized duration description | Temporal duration | skos:definition | Description of temporal extent structured with separate values for the various elements of a calendar-clock system. | 4 |
| http://www.w3.org/2006/time#Instant | Time instant | Temporal entity | skos:definition | A temporal entity with zero extent or duration | 4 |
| http://www.w3.org/2006/time#Interval | Time interval | Temporal entity | skos:definition | A temporal entity with an extent or duration | 4 |
| http://www.w3.org/2006/time#MonthOfYear | Month of year | Date-Time description | skos:definition | The month of the year | 4 |
| http://www.w3.org/2006/time#ProperInterval | Proper interval | Time interval | skos:definition | A temporal entity with non-zero extent or duration, i.e. for which the value of the beginning and end are different | 4 |
| http://www.w3.org/2006/time#TRS | Temporal Reference System | — | skos:definition | A temporal reference system, such as a temporal coordinate system (with an origin, direction, and scale), a calendar-clock combination, or a (possibly hierarchical) ordinal system.   This is a stub class, representing the set of all temporal reference systems. | 4 |
| http://www.w3.org/2006/time#TemporalDuration | Temporal duration | — | skos:definition | Time extent; duration of a time interval separate from its particular start position | 4 |
| http://www.w3.org/2006/time#TemporalEntity | Temporal entity | Thing | skos:definition | A temporal interval or instant. | 4 |
| http://www.w3.org/2006/time#TemporalPosition | Temporal position | — | skos:definition | A position on a time-line | 4 |
| http://www.w3.org/2006/time#TemporalUnit | Temporal unit | Temporal duration | skos:definition | A standard duration, which provides a scale factor for a time extent, or the granularity or precision for a time position. | 4 |
| http://www.w3.org/2006/time#TimePosition | Time position | Temporal position | skos:definition | A temporal position described using either a (nominal) value from an ordinal reference system, or a (numeric) value in a temporal coordinate system.  | 4 |
| http://www.w3.org/2006/time#TimeZone | Time Zone | — | skos:definition | A Time Zone specifies the amount by which the local time is offset from UTC.  	A time zone is usually denoted geographically (e.g. Australian Eastern Daylight Time), with a constant value in a given region.  The region where it applies and the offset from UTC are specified by a locally recognised governing authority. | 4 |
