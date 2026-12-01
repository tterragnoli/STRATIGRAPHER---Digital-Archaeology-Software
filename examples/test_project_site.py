"""Example: creating and validating Project and Site models."""

from datetime import date

from pydantic import ValidationError

from stratigrapher.models import Project, Site


def main() -> None:
    """Demonstrate the Project and Site models."""
    print("=" * 60)
    print("STRATIGRAPHER — Project and Site models demo")
    print("=" * 60)

    # --- 1. Valid project ---
    print("\n1. Creating a VALID project...")
    project = Project(
        project_id="PROJ-001",
        name="Example Excavation",
        description="A test excavation project",
        director="Tommaso Terragnoli",
        institution="University of Cologne",
        country="Italy",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
    )
    print(f"   OK: {project.project_id} — {project.name}")
    print(f"   Director: {project.director}")

    # --- 2. Valid site ---
    print("\n2. Creating a VALID site...")
    site = Site(
        site_id="SITE-001",
        project_id="PROJ-001",
        name="Example Site",
        description="A test archaeological site",
        latitude=41.9028,
        longitude=12.4964,
        elevation=20.0,
    )
    print(f"   OK: {site.site_id} — {site.name}")
    print(f"   Coordinates: {site.latitude}, {site.longitude}")

    # --- 3. Invalid project: missing name ---
    print("\n3. Trying to create an INVALID project (missing name)...")
    try:
        Project(project_id="PROJ-002")
    except ValidationError as e:
        print("   Validation failed (as expected):")
        for error in e.errors():
            print(f"      - {error['loc']}: {error['msg']}")

    # --- 4. Invalid site: latitude out of range ---
    print("\n4. Trying to create an INVALID site (latitude > 90)...")
    try:
        Site(
            site_id="SITE-002",
            project_id="PROJ-001",
            name="Invalid Site",
            latitude=100.0,
        )
    except ValidationError as e:
        print("   Validation failed (as expected):")
        for error in e.errors():
            print(f"      - {error['loc']}: {error['msg']}")

    print("\n" + "=" * 60)
    print("Demo complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()