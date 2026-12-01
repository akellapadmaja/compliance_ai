import hashlib
import os

from fastapi import FastAPI, Depends, File, Form, UploadFile, HTTPException
from pydantic import BaseModel
from datetime import datetime

from retrieval.retriever_factory import RetrieverFactory
from services.compliance_analyzer import ComplianceAnalyzer
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database.connection import get_db, Base, engine
from database.models import Framework, Document, Requirement, ComplianceAnalysis, ComplianceResult
from storage.blob_storage import upload_file, download_file
from ingestion.organization.organization_handler import OrganizationHandler
from storage.checkpoint_store import CheckpointStore

from ingestion.framework.framework_handler import FrameworkHandler
from document.reader import DocumentReader

app = FastAPI()

analysis_status = {}
cancelled_runs = set()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ComplianceRequest(BaseModel):
    framework_id: int
    document_ids: list[int]


class FrameworkStatusRequest(BaseModel):
    status: str


class PublishRequirement(BaseModel):
    requirement: str
    clause_id: str
    clause_title: str


class PublishFrameworkRequest(BaseModel):
    name: str
    version: str
    source_document: str
    requirements: list[PublishRequirement]


@app.post("/compliance/cancel/{run_id}")
def cancel_compliance_analysis(run_id: str):

    cancelled_runs.add(run_id)

    analysis_status[run_id] = {
        "status": "Cancelling",
        "message": "Cancelling compliance analysis..."
    }

    return {
        "success": True,
        "message": "Cancellation requested."
    }

@app.get("/compliance/status/{run_id}")
def get_compliance_status(run_id: str):

    return analysis_status.get(
        run_id,
        {
            "status": "Not Started"
        }
    )

Base.metadata.create_all(bind = engine)

organization_handler = OrganizationHandler()

@app.get("/compliance/reports")
def get_compliance_reports(
    db: Session = Depends(get_db)
):
    analyses = (
        db.query(ComplianceAnalysis)
        .order_by(ComplianceAnalysis.created_at.desc())
        .all()
    )

    reports = []

    for analysis in analyses:

        status_counts = {}

        for result in analysis.results:
            status = result.status or "Unknown"
            status_counts[status] = (
                status_counts.get(status, 0) + 1
            )

        reports.append({
            "id": analysis.id,
            "run_id": analysis.run_id,
            "framework": {
                "name": analysis.framework.name,
                "version": analysis.framework.version
            },
            "created_at": analysis.created_at.isoformat(),
            "status": analysis.status,
            "documents": [
                {
                    "id": document.id,
                    "filename": document.filename
                }
                for document in analysis.documents
            ],
            "total_requirements": len(analysis.results),
            "status_counts": status_counts
        })

    return reports


@app.get("/compliance/reports/{analysis_id}")
def get_compliance_report(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    analysis = (
        db.query(ComplianceAnalysis)
        .filter(ComplianceAnalysis.id == analysis_id)
        .first()
    )

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Compliance report not found"
        )

    return {
        "id": analysis.id,
        "run_id": analysis.run_id,
        "framework": {
            "name": analysis.framework.name,
            "version": analysis.framework.version
        },
        "created_at": analysis.created_at.isoformat(),
        "status": analysis.status,

        "documents": [
            {
                "id": document.id,
                "filename": document.filename
            }
            for document in analysis.documents
        ],

        "total_requirements": len(analysis.results),

        "results": [
            {
                "clause_id": result.clause_id,
                "requirement": result.requirement,
                "status": result.status,
                "reason": result.reason,
                "evidence": result.evidence
            }
            for result in analysis.results
        ]
    }


@app.get("/")
def home():
    return {"message": "Compliance AI API is running"}


@app.get("/frameworks")
def get_frameworks(db: Session = Depends(get_db)):

    frameworks = db.query(Framework).all()
    return [
        {
            "id": framework.id,
            "framework_id": framework.framework_id,
            "name": framework.name,
            "version": framework.version,
            "status": framework.status,
            "source_document": framework.source_document,
            "requirement_count": len(framework.requirements)
        }
        for framework in frameworks
    ]


@app.patch("/frameworks/{framework_id}/status")
def update_framework_status(
    framework_id: int,
    request: FrameworkStatusRequest,
    db: Session = Depends(get_db)
):
    framework = (
        db.query(Framework)
        .filter(Framework.id == framework_id)
        .first()
    )

    if not framework:
        return {
            "success": False,
            "message": "Framework not found"
        }

    allowed_statuses = [
        "active",
        "historical",
        "dismissed"
    ]

    new_status = request.status.lower()

    if new_status not in allowed_statuses:
        return {
            "success": False,
            "message": "Invalid framework status"
        }

    # Prevent the only available version from being
    # marked as historical.
    if new_status == "historical":
        other_versions = (
            db.query(Framework)
            .filter(
                Framework.name == framework.name,
                Framework.id != framework.id
            )
            .count()
        )

        if other_versions == 0:
            return {
                "success": False,
                "message": (
                    "This is the only available version of this "
                    "framework and cannot be marked as Historical. "
                    "Please upload a new version first."
                )
            }

    framework.status = new_status

    db.commit()
    db.refresh(framework)

    return {
        "success": True,
        "message": "Framework status updated successfully",
        "framework_id": framework.id,
        "status": framework.status
    }


@app.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    blob_url = upload_file(
        file.file,
        file.filename
    )

    file.file.seek(0)

    content_hash = hashlib.sha256(
        file.file.read()
    ).hexdigest()

    file.file.seek(0)

    document_type = file.filename.split(".")[-1].lower()

    document = Document(
        filename=file.filename,
        content_hash=content_hash,
        blob_name=file.filename,
        blob_url=blob_url,
        document_type=document_type
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return {
        "id": document.id,
        "filename": document.filename,
        "blob_url": document.blob_url,
        "document_type": document.document_type,
        "message": "Document uploaded successfully"
    }


@app.post("/frameworks/upload")
async def upload_framework(
    name: str = Form(...),
    version: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        # ---------------------------------------------
        # Save uploaded framework temporarily
        # ---------------------------------------------

        file_extension = os.path.splitext(file.filename)[1].lower()

        if file_extension not in [".pdf", ".docx"]:
            return {
                "success": False,
                "message": "Only PDF and DOCX files are supported."
            }

        temp_file_path = f"temp_framework{file_extension}"

        with open(temp_file_path, "wb") as buffer:
            buffer.write(await file.read())

        # ---------------------------------------------
        # Upload original document to Azure Blob
        # ---------------------------------------------

        file.file.seek(0)

        blob_url = upload_file(
            file.file,
            file.filename
        )

        # ---------------------------------------------
        # Read framework document
        # ---------------------------------------------

        reader = DocumentReader()

        framework_text = reader.read(
            temp_file_path
        )

        # ---------------------------------------------
        # Extract clauses + requirements
        # ---------------------------------------------

        framework_handler = FrameworkHandler()

        requirements = framework_handler.process(
            framework_text
        )

        # ---------------------------------------------
        # Return extracted requirements for admin review
        # ---------------------------------------------

        if os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except PermissionError:
                print(
                    f"Warning: Could not remove temporary file: "
                    f"{temp_file_path}"
                )

        return {
            "success": True,
            "message": "Framework uploaded and requirements extracted successfully.",
            "name": name,
            "version": version,
            "source_document": file.filename,
            "blob_url": blob_url,
            "requirement_count": len(requirements),
            "requirements": requirements
        }


        # ---------------------------------------------
        # Cleanup
        # ---------------------------------------------

        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

        return {
            "success": True,
            "message": "Framework uploaded and requirements extracted successfully.",
            "framework_id": framework.id,
            "name": framework.name,
            "version": framework.version,
            "requirement_count": len(requirements)
        }

    except Exception as e:

        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

        print("FRAMEWORK UPLOAD ERROR:")
        print(str(e))

        return {
            "success": False,
            "message": str(e)
        }


@app.post("/frameworks/publish")
def publish_framework(
    request: PublishFrameworkRequest,
    db: Session = Depends(get_db)
):
    try:
        framework_id = f"{request.name}_{request.version}"

        existing_framework = (
            db.query(Framework)
            .filter(
                Framework.framework_id == framework_id
            )
            .first()
        )

        if existing_framework:
            return {
                "success": False,
                "message": (
                    "A framework with this name and version "
                    "already exists."
                )
            }

        framework = Framework(
            framework_id=framework_id,
            name=request.name,
            version=request.version,
            status="Active",
            source_document=request.source_document
        )

        db.add(framework)
        db.flush()

        for item in request.requirements:
            db_requirement = Requirement(
                framework_id=framework.id,
                requirement=item.requirement,
                clause_id=item.clause_id,
                clause_title=item.clause_title
            )

            db.add(db_requirement)

        db.commit()
        db.refresh(framework)

        return {
            "success": True,
            "message": (
                "Framework published successfully."
            ),
            "framework_id": framework.id,
            "name": framework.name,
            "version": framework.version,
            "requirement_count": len(
                request.requirements
            )
        }

    except Exception as e:
        db.rollback()

        print("FRAMEWORK PUBLISH ERROR:")
        print(str(e))

        return {
            "success": False,
            "message": str(e)
        }


@app.get("/compliance/run-id")
def get_compliance_run_id(
    framework_id: int,
    document_ids: str,
    db: Session = Depends(get_db)
):
    framework = (
        db.query(Framework)
        .filter(Framework.id == framework_id)
        .first()
    )

    if not framework:
        return {
            "success": False,
            "message": "Framework not found"
        }

    ids = [
        int(document_id)
        for document_id in document_ids.split(",")
    ]

    documents = (
        db.query(Document)
        .filter(Document.id.in_(ids))
        .all()
    )

    if not documents:
        return {
            "success": False,
            "message": "No organization documents found"
        }

    document_hashes = sorted(
        document.content_hash
        for document in documents
    )

    analysis_key = (
        f"{framework.id}_"
        f"{'_'.join(document_hashes)}"
    )

    run_id = hashlib.sha256(
        analysis_key.encode("utf-8")
    ).hexdigest()

    return {
        "success": True,
        "run_id": run_id
    }


@app.post("/compliance/analyze")
def analyze_compliance(
    request: ComplianceRequest,
    db: Session = Depends(get_db)
):
    try:

        # --------------------------------------------------
        # LOAD SELECTED FRAMEWORK
        # --------------------------------------------------

        framework = (
            db.query(Framework)
            .filter(Framework.id == request.framework_id)
            .first()
        )

        if not framework:
            return {
                "success": False,
                "message": "Framework not found"
            }


        # --------------------------------------------------
        # INDEX ORGANIZATION DOCUMENTS
        # --------------------------------------------------

        organization_handler = OrganizationHandler()

        documents = (
            db.query(Document)
            .filter(Document.id.in_(request.document_ids))
            .all()
        )

        # --------------------------------------------------
        # CREATE RUN ID
        # --------------------------------------------------

        document_hashes = sorted(
            document.content_hash
            for document in documents
        )

        analysis_key = (
            f"{framework.id}_"
            f"{'_'.join(document_hashes)}"
        )

        run_id = hashlib.sha256(
            analysis_key.encode("utf-8")
        ).hexdigest()


        analysis_status[run_id] = {
            "status": "Indexing",
            "message": "Starting document indexing..."
        }

        if not documents:
            return {
                "success": False,
                "message": "No organization documents uploaded"
            }

        print()
        print("=" * 70)
        print("INDEXING ORGANIZATION DOCUMENTS")
        print("=" * 70)

        temp_paths = []

        try:

            for document in documents:

                analysis_status[run_id] = {
                    "status": "Indexing",
                    "message": f"Indexing {document.filename}..."
                }

                print(
                    f"Indexing {document.filename}..."
                )

                temp_file_path = download_file(
                    document.blob_name
                )

                temp_paths.append(temp_file_path)

                organization_handler.process(
                    [temp_file_path],
                    [document.filename],
                    [document.id]
                )

                analysis_status[run_id] = {
                    "status": "Indexing",
                    "message": f"✓ {document.filename} indexed successfully."
                }

                print(
                    f"✓ {document.filename} indexed successfully."
                )

        finally:

            for path in temp_paths:

                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except PermissionError:
                        print(
                            f"Warning: Could not remove temporary file: {path}"
                        )

        analysis_status[run_id] = {
            "status": "Indexing Complete",
            "message": "All organization documents indexed successfully."
        }

        print()
        print("✓ Organization documents indexed successfully.")



        # --------------------------------------------------
        # CREATE RETRIEVER
        # --------------------------------------------------

        retriever = RetrieverFactory.get_retriever()


        # --------------------------------------------------
        # CREATE COMPLIANCE ANALYZER
        # --------------------------------------------------

        compliance_analyzer = ComplianceAnalyzer()
        checkpoint_store = CheckpointStore()


        # --------------------------------------------------
        # ANALYZE REQUIREMENTS
        # --------------------------------------------------

        checkpoint = checkpoint_store.load(run_id)

        if checkpoint:
            checkpoint_content_hashes = checkpoint.get(
                "content_hashes",
                []
            )

            current_content_hashes = sorted(
                document.content_hash
                for document in documents
            )

            if checkpoint_content_hashes == current_content_hashes:
                checkpoint_results = checkpoint.get(
                    "results",
                    {}
                )
            else:
                print(
                    "Checkpoint document selection does not "
                    "match current documents. Starting fresh."
                )

                checkpoint_results = {}

        else:
            checkpoint = {
                "run_id": run_id,
                "content_hashes": sorted(
                    document.content_hash
                    for document in documents
                ),
                "results": {}
            }

            checkpoint_store.save(
                run_id,
                checkpoint
            )

            checkpoint_results = {}

        results = []

        requirements = framework.requirements

        total = len(requirements)

        print()
        print("=" * 70)
        print("COMPLIANCE ANALYSIS")
        print("=" * 70)
        print(f"Framework : {framework.name}")
        print(f"Version   : {framework.version}")
        print(f"Requirements : {total}")
        print("=" * 70)


        for index, requirement in enumerate(
            requirements,
            start=1
        ):
            if run_id in cancelled_runs:
                analysis_status[run_id] = {
                    "status": "Cancelled",
                    "message": "Compliance analysis cancelled."
                }

                cancelled_runs.discard(run_id)

                return {
                    "success": False,
                    "cancelled": True,
                    "message": "Compliance analysis cancelled."
                }

            requirement_key = (
                f"{requirement.clause_id}::"
                f"{requirement.requirement}"
            )

            analysis_status[run_id] = {
                "status": "Analyzing",
                "message": f"Analyzing {index}/{total} requirements"
            }


            if requirement_key in checkpoint_results:
                result = checkpoint_results[requirement_key]

                results.append({
                    "clause_id": requirement.clause_id,
                    "clause_title": requirement.clause_title,
                    "requirement": requirement.requirement,
                    "result": result
                })

                continue

            print()
            print(
                f"Analyzing requirement "
                f"{index}/{total} — "
                f"Clause {requirement.clause_id}"
            )


            # --------------------------------------------------
            # RETRIEVE EVIDENCE
            # --------------------------------------------------
            print("SELECTED DOCUMENT IDS:", request.document_ids)
            evidence = retriever.retrieve(
                requirement.requirement,
                document_ids=request.document_ids
            )


            # --------------------------------------------------
            # COMPLIANCE ANALYSIS
            # --------------------------------------------------

            requirement_data = {
                "clause_id": requirement.clause_id,
                "clause_title": requirement.clause_title,
                "requirement": requirement.requirement
            }

            result = compliance_analyzer.analyze(
                requirement_data,
                evidence,
                run_id=run_id
            )


            if result.get("status") != "Analysis Error":
                checkpoint_results[requirement_key] = result

                checkpoint["results"] = checkpoint_results

                checkpoint_store.save(
                    run_id,
                    checkpoint
                )


            results.append({
                "clause_id": requirement.clause_id,
                "clause_title": requirement.clause_title,
                "requirement": requirement.requirement,
                "result": result
            })


        analysis_status[run_id] = {
            "status": "Completed",
            "message": "Requirement analysis completed."
        }


        print()
        print("=" * 70)
        print("COMPLIANCE ANALYSIS COMPLETED")
        print("=" * 70)


        # --------------------------------------------------
        # SAVE COMPLETED ANALYSIS REPORT
        # --------------------------------------------------

        analysis = ComplianceAnalysis(
            run_id=run_id,
            framework_id=framework.id,
            status="Completed"
        )

        analysis.documents = documents

        db.add(analysis)
        db.flush()

        for item in results:

            result_data = item["result"]

            compliance_result = ComplianceResult(
                analysis_id=analysis.id,
                clause_id=item["clause_id"],
                requirement=item["requirement"],
                status=result_data.get("status", ""),
                reason=result_data.get("reason", ""),
                evidence=str(
                    result_data.get(
                        "matched_evidence",
                        []
                    )
                )
            )

            db.add(compliance_result)

        db.commit()


        return {
            "success": True,
            "framework": {
                "id": framework.id,
                "name": framework.name,
                "version": framework.version
            },
            "total_requirements": total,
            "results": results
        }


    except Exception as e:

        print()
        print("COMPLIANCE ANALYSIS ERROR:")
        print(str(e))

        return {
            "success": False,
            "message": str(e)
        }
