# Changelog

## v0.26

- **Amaron** use a heavier Regular and Italic weight (500). 
- **Amaron Text** uses the same Regular and Italic weight (400).

Both families use the same bold weight (700) and contain the following adjustments:

- Standard ligatures now take priority over contextual alternates, as in NV Bitter. Words such as “fine” and “official” use the joined forms by default. Readers that disable ligatures still show separate letters.
- Italic and Bold Italic now use the same small-cap substitutions as the upright styles, including accented letters such as ö and ü.
- Added a footnote return arrow (↩) and a narrow no-break space (U+202F). The new space is half the width of a word space.
- Fixed combining accents that sat beside a letter or collided when stacked. The build now checks accent placement above and below Latin letters, including Lithuanian dotted letters and stacked marks.
