import pytest

from report_repository import ReportRepository


@pytest.fixture
def financial_result():

    return {
        "status": "success",
        "task": "es",
        "metrics": {
            "Expected Shortfall": 53304.28
        },
    }


# 1. Test report creation
def test_create_report(tmp_path, financial_result):

    repository = ReportRepository(
        tmp_path / "test.sqlite3"
    )

    report_id = repository.create_report(
        financial_result
    )

    report = repository.get_report(
        report_id
    )

    assert report["status"] == "pending"

    assert report["result"] == financial_result


# 2. Test persistent report recovery
def test_persistence(tmp_path, financial_result):

    db_path = tmp_path / "test.sqlite3"

    repository_1 = ReportRepository(db_path)

    report_id = repository_1.create_report(
        financial_result
    )

    repository_1.decide(
        report_id,
        approved=True,
    )

    repository_2 = ReportRepository(db_path)

    report = repository_2.get_report(
        report_id
    )

    assert report["status"] == "approved"


# 3. Test report rejection
def test_rejection(tmp_path, financial_result):

    repository = ReportRepository(
        tmp_path / "test.sqlite3"
    )

    report_id = repository.create_report(
        financial_result
    )

    repository.decide(
        report_id,
        approved=False,
    )

    report = repository.get_report(report_id)

    assert report["status"] == "rejected"


# 4. Prevent repeated approval
def test_duplicate_decision(
    tmp_path,
    financial_result,
):

    repository = ReportRepository(
        tmp_path / "test.sqlite3"
    )

    report_id = repository.create_report(
        financial_result
    )

    repository.decide(report_id, True)

    with pytest.raises(ValueError):

        repository.decide(report_id, False)


# 5. Test unknown report
def test_unknown_report(tmp_path):

    repository = ReportRepository(
        tmp_path / "test.sqlite3"
    )

    assert repository.get_report(
        "unknown"
    ) is None


# 6. Test SQL injection resistance
def test_sql_injection(
    tmp_path,
    financial_result,
):

    repository = ReportRepository(
        tmp_path / "test.sqlite3"
    )

    report_id = repository.create_report(
        financial_result
    )

    result = repository.get_report(
        "' OR 1=1 --"
    )

    assert result is None

    assert repository.get_report(
        report_id
    ) is not None


# 7. Test pending report listing
def test_pending_reports(
    tmp_path,
    financial_result,
):

    repository = ReportRepository(
        tmp_path / "test.sqlite3"
    )

    report_id = repository.create_report(
        financial_result
    )

    pending = repository.list_pending()

    assert pending[0]["report_id"] == report_id

    repository.decide(report_id, True)

    assert repository.list_pending() == []