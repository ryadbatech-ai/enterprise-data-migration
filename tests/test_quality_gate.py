import pytest
from pyspark.sql import SparkSession

from src.business_rules.target_mapping import select_target_columns
from src.validation.quality_gate import select_valid_records


@pytest.fixture(scope="module")
def spark():
    session = (
        SparkSession.builder.master("local[2]")
        .appName("quality-gate-tests")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()


def test_quality_gate_rejects_all_blocking_anomalies(spark):
    columns = [
        "Target_External_ID", "External_ID", "Legacy_System_ID", "Customer_ID",
        "Clean_Customer_ID", "Target_Status", "Region_Code", "City_Code",
        "Street_1", "Street_2", "Street_3", "registry_id",
    ]
    rows = [
        ("CRM_IDF_1", "1", "A", "111", "111", "Active", "IDF", "PAR", "Main St", "", "", "111"),
        ("CRM_IDF_2", "2", "A", "222", "222", "Active", None, None, "Main St", "", "", "222"),
        ("CRM_IDF_3", "3", "A", "333", "333", "Active", "IDF", "PAR", "Main St", "", "", None),
        ("CRM_IDF_4", "4", "A", "444", "444", None, "IDF", "PAR", "Main St", "", "", "444"),
        ("CRM_IDF_5", "5", "A", "555", "555", "Active", "IDF", "PAR", "", "", "", "555"),
        ("CRM_IDF_6", "6", "A", "666", "666", "Active", "IDF", "PAR", "Main St", "", "", "666"),
        ("CRM_IDF_6", "6", "A", "666", "666", "Active", "IDF", "PAR", "Main St", "", "", "666"),
    ]
    processed = spark.createDataFrame(rows, columns)
    target = select_target_columns(processed)

    result = select_valid_records(processed, target)
    assert [row.Target_External_ID for row in result.collect()] == ["CRM_IDF_1"]
