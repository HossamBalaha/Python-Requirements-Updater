# Attribution

## Project Author

**Python Requirements Updater** was created and is maintained by **Hossam Magdy Balaha** — Ph.D. Candidate and Graduate
Teaching Assistant at the Bioengineering Department, J.B. Speed School of Engineering, University of Louisville (USA),
and Assistant Lecturer at the Computer Engineering and Control Systems Department, Faculty of Engineering, Mansoura
University (Egypt).

- Portfolio: <https://hossambalaha.github.io/>
- GitHub: <https://github.com/HossamBalaha>
- Contact: <hmbala01@louisville.edu>

Copyright (c) 2026 Hossam Magdy Balaha. Licensed under the MIT License — see [LICENSE](LICENSE)
and [COPYRIGHT](COPYRIGHT).

## Citing This Work

If you use this software in your research, please cite it as described in the
machine-readable [CITATION.cff](CITATION.cff) file, or in BibTeX form:

```bibtex
@software{Balaha_Python_Requirements_Updater_2026,
    author = {Balaha, Hossam Magdy},
    title = {{Python Requirements Updater}},
    year = {2026},
    version = {1.1.0},
    url = {https://github.com/HossamBalaha/Python-Requirements-Updater}
}
```

## Third-Party Components and Services

This toolkit is deliberately dependency-light. The following external components and services are relied upon, with
gratitude to their authors and maintainers:

| Component                                                                                                                    | License                  | Role in This Project                                                   |
|------------------------------------------------------------------------------------------------------------------------------|--------------------------|------------------------------------------------------------------------|
| [Python](https://www.python.org/) and its standard library (`re`, `os`, `sys`, `datetime`, `platform`, `importlib.metadata`) | PSF License Agreement    | Runtime for all five scripts; package enumeration for export and audit |
| [requests](https://requests.readthedocs.io/) by Kenneth Reitz and the Requests project                                       | Apache License 2.0       | HTTP client used by `UpdateRequirements.py` for PyPI API calls         |
| [PyPI JSON API](https://docs.pypi.org/api/json/) operated by the Python Software Foundation                                  | —                        | Source of latest-version metadata queried by the updater               |
| [Keep a Changelog](https://keepachangelog.com/) format and [shields.io](https://shields.io/) badges conventions              | CC BY / MIT respectively | Documentation conventions used in `README.md` and `CHANGELOG.md`       |

No third-party code is bundled inside this repository; the components above are runtime or documentation dependencies
only. See [NOTICE](NOTICE) for the formal notices.
