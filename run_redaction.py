"""Small local example; set INFRAI_API_KEY before connecting to Infrai."""

from src.redact_service import CourseDelivery, archive_delivery, client_from_environment


def main() -> None:
    delivery = CourseDelivery(
        course_id="history-201",
        learner_id="learner-42",
        deadline="2026-12-15",
        educator_report="complete",
        pdf=b"replace with the source PDF bytes",
    )
    redacted = archive_delivery(delivery, client_from_environment())
    print(f"archive document bytes: {len(redacted or b'')}")


if __name__ == "__main__":
    main()

