from storage.framework_repository import FrameworkRepository


def main():

    repository = FrameworkRepository()

    requirements_2024 = [
        {
            "clause_id": "1.1",
            "clause_title": "Test Clause",
            "requirement": "Test requirement from 2024"
        }
    ]

    requirements_2025 = [
        {
            "clause_id": "1.1",
            "clause_title": "Test Clause",
            "requirement": "Updated test requirement from 2025"
        }
    ]

    print("\n--- Publishing 2024 ---")

    repository.publish(
        name="Test Framework",
        version="2024",
        source_document="test_2024.pdf",
        requirements=requirements_2024
    )

    print("\nAll frameworks:")

    for framework in repository.list_frameworks():
        print(
            framework["name"],
            framework["version"],
            framework["status"]
        )

    print("\n--- Publishing 2025 ---")

    repository.publish(
        name="Test Framework",
        version="2025",
        source_document="test_2025.pdf",
        requirements=requirements_2025
    )

    print("\nAll frameworks:")

    for framework in repository.list_frameworks():
        print(
            framework["name"],
            framework["version"],
            framework["status"]
        )

    print("\n--- Active frameworks ---")

    for framework in repository.list_active_frameworks():
        print(
            framework["name"],
            framework["version"],
            framework["status"]
        )


if __name__ == "__main__":
    main()