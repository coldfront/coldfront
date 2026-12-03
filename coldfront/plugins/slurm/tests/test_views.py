# SPDX-FileCopyrightText: (C) ColdFront Authors
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from django.test import TestCase
from django.urls import reverse

from coldfront.config.env import ENV
from coldfront.core.allocation.models import AllocationStatusChoice
from coldfront.core.resource.models import ResourceType
from coldfront.core.test_helpers.factories import (
    AAttributeTypeFactory,
    AllocationAttributeFactory,
    AllocationAttributeTypeFactory,
    AllocationFactory,
    AllocationUserFactory,
    ProjectFactory,
    ProjectUserFactory,
    ResourceFactory,
    UserFactory,
)


@unittest.skipUnless(ENV.bool("PLUGIN_SLURM", default=False), "Only run Slurm tests if enabled")
class SlurmHelpViewTest(TestCase):
    def test_outsider_cannot_view_other_allocation_slurm_help(self):
        owner = UserFactory(username="owner")
        outsider = UserFactory(username="outsider")

        # owner's allocation with an account name
        cluster = ResourceFactory(resource_type=ResourceType.objects.get(name="Cluster"))
        project = ProjectFactory()
        ProjectUserFactory(project=project, user=owner)
        alloc = AllocationFactory(project=project, status=AllocationStatusChoice.objects.get(name="Active"))
        alloc.resources.add(cluster)
        AllocationUserFactory(allocation=alloc, user=owner)
        AllocationAttributeFactory(
            allocation=alloc,
            allocation_attribute_type=AllocationAttributeTypeFactory(
                name="slurm_account_name", attribute_type=AAttributeTypeFactory(name="Text"), is_private=False
            ),
            value="secret_account",
        )

        # outsider posts the owner's allocation pk -> must be denied
        self.client.force_login(outsider)
        response = self.client.post(reverse("slurm-help"), {"allocation_pk": alloc.pk})
        self.assertEqual(response.status_code, 403)
