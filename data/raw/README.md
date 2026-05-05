# Raw datasets

This directory holds the two raw Mendeley Data Excel files. They are **not**
included in this repository (the original authors release them under CC-BY 4.0
on Mendeley Data; users should download them directly to keep DOI provenance
clean).

Expected layout after download:

```
data/raw/
├── wave1/
│   └── wave1_data.xlsx     # download from https://doi.org/10.17632/ymg9nsn6kn
└── wave2/
    └── wave2_data.xlsx     # download from https://doi.org/10.17632/nv2343nwsb
```

Once both files are in place, run `code/01_harmonise_and_clean.py` first; it
will populate `data/processed/` with the harmonised analytic samples.
