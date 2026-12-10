# SPDX-FileCopyrightText: (C) ColdFront Authors
#
# SPDX-License-Identifier: AGPL-3.0-or-later

# Data migration to alter CharFields so they can be properly migrated
# into djmoney.MoneyFields

import logging

from django.db import migrations

logger = logging.getLogger(__name__)


def strip_excess_periods(value: str):
    """
    Remove periods after the first from the input string.
    Returns the corrected string if a change was made, returns None if input
    doesn't contain at least two strings.
    """
    if value.count(".") <= 1:
        return None
    part_a, part_b = value.split(".", maxsplit=1)
    new_value = part_a + "." + part_b.replace(".", "")
    return new_value


class Migration(migrations.Migration):
    def op_blank_to_zero(apps, schema_editor):
        Grant = apps.get_model("grant", "Grant")
        HistoricalGrant = apps.get_model("grant", "HistoricalGrant")
        Grant.objects.filter(direct_funding="").update(direct_funding=0)
        Grant.objects.filter(total_amount_awarded="").update(total_amount_awarded=0)
        Grant.objects.filter(percent_credit="").update(percent_credit=0)
        HistoricalGrant.objects.filter(direct_funding="").update(direct_funding=0)
        HistoricalGrant.objects.filter(total_amount_awarded="").update(total_amount_awarded=0)
        HistoricalGrant.objects.filter(percent_credit="").update(percent_credit=0)

    def op_strip_commas(apps, schema_editor):
        Grant = apps.get_model("grant", "Grant")
        HistoricalGrant = apps.get_model("grant", "HistoricalGrant")
        for grant in Grant.objects.filter(percent_credit__contains=","):
            new_value = grant.percent_credit.replace(",", "")
            logger.warning(
                f"Stripping percent_credit commas from Grant {grant.pk}: {grant.percent_value} -> {new_value}"
            )
            grant.percent_credit = new_value
            grant.save()
        for grant in HistoricalGrant.objects.filter(percent_credit__contains=","):
            new_value = grant.percent_credit.replace(",", "")
            logger.warning(
                f"Stripping percent_credit commas from HistoricalGrant {grant.pk}: {grant.percent_value} -> {new_value}"
            )
            grant.percent_credit = new_value
            grant.save()

    def op_strip_excess_periods(apps, schema_editor):
        Grant = apps.get_model("grant", "Grant")
        HistoricalGrant = apps.get_model("grant", "HistoricalGrant")

        for grant in Grant.objects.filter(direct_funding__contains="."):
            new_value = strip_excess_periods(grant.direct_funding)
            if not new_value:
                continue
            logger.warning(
                f"Stripping direct_funding excess periods from Grant {grant.pk}: {grant.direct_funding} -> {new_value}"
            )
            grant.direct_funding = new_value
            grant.save()
        for grant in Grant.objects.filter(total_amount_awarded__contains="."):
            new_value = strip_excess_periods(grant.total_amount_awarded)
            if not new_value:
                continue
            logger.warning(
                f"Stripping total_amount_awarded excess periods from Grant {grant.pk}: {grant.total_amount_awarded} -> {new_value}"
            )
            grant.total_amount_awarded = new_value
            grant.save()
        for grant in Grant.objects.filter(percent_credit__contains="."):
            new_value = strip_excess_periods(grant.percent_credit)
            if not new_value:
                continue
            logger.warning(
                f"Stripping percent_credit excess periods from Grant {grant.pk}: {grant.percent_credit} -> {new_value}"
            )
            grant.percent_credit = new_value
            grant.save()

        for grant in HistoricalGrant.objects.filter(direct_funding__contains="."):
            new_value = strip_excess_periods(grant.direct_funding)
            if not new_value:
                continue
            logger.warning(
                f"Stripping direct_funding excess periods from HistoricalGrant {grant.pk}: {grant.direct_funding} -> {new_value}"
            )
            grant.direct_funding = new_value
            grant.save()
        for grant in HistoricalGrant.objects.filter(total_amount_awarded__contains="."):
            new_value = strip_excess_periods(grant.total_amount_awarded)
            if not new_value:
                continue
            logger.warning(
                f"Stripping total_amount_awarded excess periods from HistoricalGrant {grant.pk}: {grant.total_amount_awarded} -> {new_value}"
            )
            grant.total_amount_awarded = new_value
            grant.save()
        for grant in HistoricalGrant.objects.filter(percent_credit__contains="."):
            new_value = strip_excess_periods(grant.percent_credit)
            if not new_value:
                continue
            logger.warning(
                f"Stripping percent_credit excess periods from HistoricalGrant {grant.pk}: {grant.percent_credit} -> {new_value}"
            )
            grant.percent_credit = new_value
            grant.save()

    dependencies = [
        ("grant", "0003_alter_historicalgrant_options_and_more"),
    ]

    operations = [
        migrations.RunPython(op_blank_to_zero),
        migrations.RunPython(op_strip_commas),
        migrations.RunPython(op_strip_excess_periods),
    ]
