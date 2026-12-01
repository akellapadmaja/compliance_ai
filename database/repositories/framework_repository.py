from sqlalchemy.orm import Session

from database.models import Framework, Requirement


class FrameworkRepository:

    def _framework_id(self, name, version):
        return f"{name.lower().replace(' ', '_')}_framework_{version}"

    def exists(self, db, name, version):
        framework_id = self._framework_id(name, version)
        return (
            db.query(Framework)
            .filter(Framework.framework_id == framework_id)
            .first()
            is not None
        )

    def list_frameworks(self, db):
        return (
            db.query(Framework)
            .order_by(Framework.id.desc())
            .all()
        )

    def list_active(self, db):
        return (
            db.query(Framework)
            .filter(Framework.status == "active")
            .all()
        )

    def update_status(self, db, framework_id, new_status):
        framework = (
            db.query(Framework)
            .filter(Framework.id == framework_id)
            .first()
        )

        if framework is None:
            raise ValueError("Framework not found.")

        # Do not allow the only active version to be deactivated
        if (
            framework.status == "active"
            and new_status in {"historical", "dismissed"}
        ):
            active_count = (
                db.query(Framework)
                .filter(
                    Framework.name == framework.name,
                    Framework.status == "active"
                )
                .count()
            )

            if active_count == 1:
                raise ValueError(
                    "This is the only active version of this framework. "
                    "Activate another version before changing its status."
                )

        # If activating a version, make any other active version historical
        if new_status == "active":
            (
                db.query(Framework)
                .filter(
                    Framework.name == framework.name,
                    Framework.status == "active",
                    Framework.id != framework.id
                )
                .update({"status": "historical"})
            )

        framework.status = new_status

        db.commit()
        db.refresh(framework)

        return framework

    def publish(
        self,
        db,
        name,
        version,
        source_document,
        requirements
    ):
        framework_id = self._framework_id(name, version)

        # Prevent duplicate version
        if self.exists(db, name, version):
            raise ValueError(
                f"Framework already exists: {name} {version}"
            )

        # Make previous active versions historical
        (
            db.query(Framework)
            .filter(
                Framework.name == name,
                Framework.status == "active"
            )
            .update({"status": "historical"})
        )

        # Create new active framework
        framework = Framework(
            framework_id=framework_id,
            name=name,
            version=version,
            status="active",
            source_document=source_document
        )

        for req in requirements:
            framework.requirements.append(
                Requirement(
                    requirement=req["requirement"],
                    clause_id=req["clause_id"],
                    clause_title=req["clause_title"]
                )
            )

        db.add(framework)
        db.commit()
        db.refresh(framework)

        return framework
