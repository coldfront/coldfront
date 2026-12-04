# SPDX-FileCopyrightText: (C) ColdFront Authors
#
# SPDX-License-Identifier: AGPL-3.0-or-later

# Data migration to alter CharFields so they can be properly migrated
# into djmoney.MoneyFields

from django.db import migrations


class Migration(migrations.Migration):
    def blank_to_zero(apps, schema_editor):
        Grant = apps.get_model("grant", "Grant")
        HistoricalGrant = apps.get_model("grant", "HistoricalGrant")
        Grant.objects.filter(direct_funding="").update(direct_funding=0)
        Grant.objects.filter(total_amount_awarded="").update(total_amount_awarded=0)
        Grant.objects.filter(percent_credit="").update(percent_credit=0)
        HistoricalGrant.objects.filter(direct_funding="").update(direct_funding=0)
        HistoricalGrant.objects.filter(total_amount_awarded="").update(total_amount_awarded=0)
        HistoricalGrant.objects.filter(percent_credit="").update(percent_credit=0)

    def strip_commas(apps, schema_editor):
        Grant = apps.get_model("grant", "Grant")
        HistoricalGrant = apps.get_model("grant", "HistoricalGrant")
        for grant in Grant.objects.filter(percent_credit__contains=","):
            grant.percent_credit = grant.percent_credit.replace(",", "")
            grant.save()
        for grant in HistoricalGrant.objects.filter(percent_credit__contains=","):
            grant.percent_credit = grant.percent_credit.replace(",", "")
            grant.save()

    def strip_excess_periods(apps, schema_editor):
        Grant = apps.get_model("grant", "Grant")
        HistoricalGrant = apps.get_model("grant", "HistoricalGrant")

        for grant in Grant.objects.filter(direct_funding__contains="."):
            part_a, part_b = grant.direct_funding.split(".", maxsplit=1)
            grant.direct_funding = part_a + "." + part_b.replace(".", "")
            grant.save()
        for grant in Grant.objects.filter(total_amount_awarded__contains="."):
            part_a, part_b = grant.total_amount_awarded.split(".", maxsplit=1)
            grant.total_amount_awarded = part_a + "." + part_b.replace(".", "")
            grant.save()
        for grant in Grant.objects.filter(percent_credit__contains="."):
            part_a, part_b = grant.percent_credit.split(".", maxsplit=1)
            grant.percent_credit = part_a + "." + part_b.replace(".", "")
            grant.save()

        for grant in HistoricalGrant.objects.filter(direct_funding__contains="."):
            part_a, part_b = grant.direct_funding.split(".", maxsplit=1)
            grant.direct_funding = part_a + "." + part_b.replace(".", "")
            grant.save()
        for grant in HistoricalGrant.objects.filter(total_amount_awarded__contains="."):
            part_a, part_b = grant.total_amount_awarded.split(".", maxsplit=1)
            grant.total_amount_awarded = part_a + "." + part_b.replace(".", "")
            grant.save()
        for grant in HistoricalGrant.objects.filter(percent_credit__contains="."):
            part_a, part_b = grant.percent_credit.split(".", maxsplit=1)
            grant.percent_credit = part_a + "." + part_b.replace(".", "")
            grant.save()

    dependencies = [
        ("grant", "0003_alter_historicalgrant_options_and_more"),
    ]

    operations = [
        migrations.RunPython(blank_to_zero),
        migrations.RunPython(strip_commas),
        migrations.RunPython(strip_excess_periods),
    ]
