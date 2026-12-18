# notyetquantum-data

Data files for **Not Yet · Sociotechnical Observatory on Quantum Futures** (https://www.notyetquantum.eu), curated by Suania Acampa.

The site reads these JSON files directly from this repository. They are updated every Friday.

| File | Content |
|---|---|
| `data.json` | Science briefing: social science publications first, then physics and engineering entries |
| `policy.json` | Policy documents (EU, national, international) |
| `news.json` | News and priority issues, with stabilisation, imaginary and evidence codings |
| `indicators.json` | Indicators and promises tracked over time |
| `about.json` | The initiative: contacts and publications |

## Licence and citation

The data are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite them as indicated in `CITATION.cff`: Acampa, S., *Not Yet · Sociotechnical Observatory on Quantum Futures*, https://www.notyetquantum.eu.

The public website is generated from `sito/` into `docs/` by `python3 sito/gen.py` and served by GitHub Pages.
