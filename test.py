import os

from document.reader import DocumentReader
from document.cleaner import DocumentCleaner

from ingestion.framework.framework_handler import FrameworkHandler
from ingestion.organization.organization_handler import OrganizationHandler

from retrieval.retriever_factory import RetrieverFactory
from services.compliance_analyzer import ComplianceAnalyzer


FRAMEWORK_PATH = r"C:\Users\imakh\OneDrive\Desktop\Fictional_RBI_Framework.docx"

ORGANIZATION_FILES = [
    r"C:\Users\imakh\Downloads\Information_Security_Policy.docx",
    r"C:\Users\imakh\Downloads\Customer_Onboarding_Policy.docx",
    r"C:\Users\imakh\Downloads\AML_Monitoring_SOP.docx"
]


def main():

    reader = DocumentReader()
    cleaner = DocumentCleaner()

    print("=" * 80)
    print("PROCESSING FRAMEWORK DOCUMENT")
    print("=" * 80)

    framework_text = reader.read(FRAMEWORK_PATH)
    framework_text = cleaner.clean(framework_text)

    framework_handler = FrameworkHandler()

    requirements = framework_handler.process(framework_text)

    print(f"\nTotal Requirements : {len(requirements)}")

    print("\nFirst Five Requirements\n")

    for requirement in requirements[:5]:

        print("-" * 80)
        print(f"Clause ID    : {requirement['clause_id']}")
        print(f"Clause Title : {requirement['clause_title']}")
        print(f"Requirement  : {requirement['requirement']}")

    print("\n")
    print("=" * 80)
    print("INDEXING ORGANIZATION DOCUMENTS")
    print("=" * 80)

    organization_handler = OrganizationHandler()

    organization_handler.process(ORGANIZATION_FILES)

    print("\nOrganization documents indexed successfully.")

    retriever = RetrieverFactory.get_retriever()

    compliance_analyzer = ComplianceAnalyzer()

    print("\n")
    print("=" * 80)
    print("COMPLIANCE ANALYSIS")
    print("=" * 80)

    for requirement in requirements:

        print("\n")
        print("=" * 80)
        print(f"Requirement : {requirement['clause_id']}")
        print("=" * 80)

        print(f"Clause ID    : {requirement['clause_id']}")
        print(f"Clause Title : {requirement['clause_title']}")
        print(f"Requirement  : {requirement['requirement']}")

        evidence = retriever.retrieve(
            requirement["requirement"]
        )

        print("\nRetrieved Evidence\n")

        for index, chunk in enumerate(evidence, start=1):

            print("-" * 80)
            print(f"Evidence {index}")
            print(f"Document : {chunk['metadata']['document_name']}")
            print("-" * 80)

        result = compliance_analyzer.analyze(
            requirement,
            evidence
        )
    
        
        print("\nCompliance Result")
        print("-" * 80)
        print(f"Status : {result['status']}")
        print(f"Reason : {result['reason']}")

if __name__ == "__main__":
    main()