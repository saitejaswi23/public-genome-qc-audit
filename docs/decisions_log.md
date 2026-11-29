# Decisions log

## 2026-11-29
- Chose a public genome quality audit of a neglected pathogen as my main project.
- Will pick the organism by data availability, using a feasibility worksheet.
- Candidate organisms: Burkholderia pseudomallei, Elizabethkingia.

- Rule: at least 50 usable assemblies for core QC. Reason: enough for basic statistics and a QC audit; fewer would make percentages unreliable.
- Rule: at least 70% of records must have a stated collection country. Reason: below this, a regional (India/South Asia) analysis is not reliable.
- ML rule: train a model only if usable assemblies reach 100 or more. Otherwise do a statistical analysis instead.
