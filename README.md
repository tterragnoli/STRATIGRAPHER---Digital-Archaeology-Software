# STRATIGRAPHER

**Professional Archaeological Stratigraphy and Context Management System**

STRATIGRAPHER is a software application for archaeological excavation recording and stratigraphic data management. It is designed for professional archaeologists, field directors, and digital archaeology researchers.

---

## Status

🚧 **Early development** — the project is in its initial setup phase. It is not yet ready for production use.

---

## Planned Features

- **Project management** — sites, areas, sectors, trenches, excavation units.
- **Stratigraphic Units (US/SU)** — structured recording forms with extensible fields.
- **Stratigraphic relationships** — covers, cuts, fills, abuts, overlies, underlies, etc.
- **Harris Matrix** — automatic generation, cycle detection, manual review.
- **Finds management** — identification, material, chronology, storage.
- **Photography** — import, link to US and finds, metadata.
- **GIS interoperability** — coordinates, CRS, GeoJSON, GeoPackage.
- **Reports and exports** — PDF, CSV, Excel, Harris Matrix exports.
- **Multilingual interface** — English, Italian, German.

---

## Technology

- **Python 3.10+** — primary language.
- **SQLite** — local database.
- **SQLAlchemy** — database ORM.
- **Pydantic** — data validation.
- **NetworkX** — stratigraphic graph operations.
- **PySide6** — desktop interface (planned).
- **FastAPI + React** — web interface (future).

---

## Development Philosophy

- **Data integrity** — archaeological data must never be lost or corrupted.
- **Scientific transparency** — every interpretation must be traceable.
- **Archaeologist in control** — the software never invents relationships or interpretations.
- **Reproducibility** — every operation must be documented and repeatable.

---

## License

MIT License

---

## Author

Tommaso Terragnoli — Master's student in Digital and Computational Archaeology, University of Cologne.