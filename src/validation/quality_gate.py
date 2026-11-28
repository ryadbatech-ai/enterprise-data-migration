"""Blocking quality gate for CRM-ready records."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.validation.duplicates import get_duplicate_external_ids
from src.validation.mandatory_fields import add_missing_fields_column


def select_valid_records(processed: DataFrame, target: DataFrame) -> DataFrame:
    """Keep only records passing reference, mapping, mandatory and uniqueness checks.

    `processed` retains reference-join columns that are intentionally excluded
    from the final target schema. Both DataFrames derive from the same rows.
    """
    eligible_source_ids = (
        processed.filter(
            F.col("City_Code").isNotNull()
            & F.col("registry_id").isNotNull()
            & F.col("Target_Status").isNotNull()
        )
        .select("Target_External_ID")
        .distinct()
    )

    validated = add_missing_fields_column(target)
    eligible = validated.filter(F.size("missing_mandatory_fields") == 0).drop(
        "missing_mandatory_fields"
    )

    duplicate_keys = get_duplicate_external_ids(target).select(
        "Target_External_ID"
    ).distinct()

    return (
        eligible.join(eligible_source_ids, "Target_External_ID", "left_semi")
        .join(duplicate_keys, "Target_External_ID", "left_anti")
    )
