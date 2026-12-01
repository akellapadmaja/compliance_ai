from database.repositories.framework_repository import FrameworkRepository


class FrameworkService:

    def __init__(self):
        self.repository = FrameworkRepository()

    def publish_framework(
        self,
        db,
        name,
        version,
        source_document,
        requirements,
        status="active"
    ):
        return self.repository.publish(
            db=db,
            name=name,
            version=version,
            source_document=source_document,
            requirements=requirements,
        )

    def update_framework_status(self, db, framework_id, new_status):
        return self.repository.update_status(
            db=db,
            framework_id=framework_id,
            new_status=new_status
        )