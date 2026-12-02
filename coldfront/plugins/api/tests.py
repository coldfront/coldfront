# SPDX-FileCopyrightText: (C) ColdFront Authors
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from rest_framework import status
from rest_framework.test import APITestCase

from coldfront.config.env import ENV
from coldfront.core.allocation.models import Allocation
from coldfront.core.project.models import Project
from coldfront.core.test_helpers.factories import (
    AllocationAttributeFactory,
    AllocationAttributeTypeFactory,
    AllocationAttributeUsageFactory,
    AllocationFactory,
    AllocationUserFactory,
    PAttributeTypeFactory,
    ProjectAttributeFactory,
    ProjectAttributeTypeFactory,
    ProjectFactory,
    ProjectStatusChoiceFactory,
    ProjectUserFactory,
    ResourceFactory,
    UserFactory,
)


@unittest.skipUnless(ENV.bool("PLUGIN_API", default=False), "Only run API tests if enabled")
class ColdfrontAPI(APITestCase):
    """Tests for the Coldfront REST API"""

    @classmethod
    def createProject(cls, user):
        project = ProjectFactory(status=ProjectStatusChoiceFactory(name="Active"))
        ProjectUserFactory(project=project, user=user)
        ProjectAttributeFactory(project=project, proj_attr_type=cls.pat)

        allocation = AllocationFactory(project=project)
        allocation.resources.add(ResourceFactory(name="test"))
        AllocationUserFactory(allocation=allocation, user=user)
        allocation_attribute = AllocationAttributeFactory(allocation=allocation)
        allocation_attribute.allocation_attribute_type.name
        AllocationAttributeUsageFactory(allocation_attribute=allocation_attribute, value=1024)

    @classmethod
    def setUpTestData(cls):
        """Test Data setup for ColdFront REST API tests."""
        cls.admin_user = UserFactory(is_staff=True, is_superuser=True)
        cls.nonadmin_user = UserFactory(is_staff=False, is_superuser=False)
        cls.pat = ProjectAttributeTypeFactory(attribute_type=PAttributeTypeFactory(name="Text"))

        for i in range(10):
            cls.createProject(cls.admin_user)
        cls.createProject(cls.nonadmin_user)

    def test_requires_login(self):
        """Test that the API requires authentication"""
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_allocation_request_api_permissions(self):
        """Test that accessing the allocation-request API view as an admin returns all
        allocations, and that accessing it as a user is forbidden"""
        # login as admin
        self.client.force_login(self.admin_user)
        response = self.client.get("/api/allocation-requests/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.client.force_login(self.nonadmin_user)
        response = self.client.get("/api/allocation-requests/", format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_allocation_api_permissions(self):
        """Test that accessing the allocation API view as an admin returns all
        allocations, and that accessing it as a user returns only the allocations
        for that user"""
        # login as admin
        self.client.force_login(self.admin_user)
        response = self.client.get("/api/allocations/?show_all=false", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 10)

        response = self.client.get("/api/allocations/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), Allocation.objects.all().count())

        self.client.force_login(self.nonadmin_user)
        response = self.client.get("/api/allocations/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_allocation_query_params(self):
        """Test that specifying the query parameters returns the related
        information"""
        # login as admin
        self.client.force_login(self.admin_user)
        response = self.client.get("/api/allocations/?allocation_users=true", format="json")
        for alloc in response.json():
            self.assertEqual(len(alloc["allocation_users"]), 1)
            self.assertIsNone(alloc["allocation_attributes"])

        response = self.client.get("/api/allocations/?allocation_attributes=true", format="json")
        for alloc in response.json():
            self.assertIsNone(alloc["allocation_users"])
            self.assertEqual(len(alloc["allocation_attributes"]), 1)
            self.assertEqual(alloc["allocation_attributes"][0]["value"], "2048")
            self.assertEqual(alloc["allocation_attributes"][0]["usage"], 1024)

        response = self.client.get("/api/allocations/?allocation_users=true&allocation_attributes=true", format="json")
        for alloc in response.json():
            self.assertEqual(len(alloc["allocation_users"]), 1)
            self.assertEqual(len(alloc["allocation_attributes"]), 1)
            self.assertEqual(alloc["allocation_attributes"][0]["value"], "2048")
            self.assertEqual(alloc["allocation_attributes"][0]["usage"], 1024)

    def test_project_api_permissions(self):
        """Confirm permissions for project API:
        admin user should be able to access everything
        Projectusers should be able to access only their projects
        """
        # login as admin
        self.client.force_login(self.admin_user)
        response = self.client.get("/api/projects/?show_all=false", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 10)

        response = self.client.get("/api/projects/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), Project.objects.all().count())

        self.client.force_login(self.nonadmin_user)
        response = self.client.get("/api/projects/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_project_query_params(self):
        """Test that specifying the query parameters returns the related
        information"""
        # login as admin
        self.client.force_login(self.admin_user)
        response = self.client.get("/api/projects/?project_users=true", format="json")
        for proj in response.json():
            self.assertEqual(len(proj["project_users"]), 1)

        response = self.client.get("/api/projects/?project_attributes=true", format="json")
        for proj in response.json():
            self.assertEqual(len(proj["project_attributes"]), 1)

        response = self.client.get("/api/projects/?allocations=true", format="json")
        for proj in response.json():
            self.assertEqual(len(proj["allocations"]), 1)

    def test_allocation_attributes_hide_private_from_nonadmin(self):
        """A non-superuser must not see private allocation attributes via the API
        (matches the allocation detail page)."""
        nonadmin_allocation = self.nonadmin_user.allocationuser_set.first().allocation

        public_type = AllocationAttributeTypeFactory(name="Core Usage (Hours)", is_private=False)
        AllocationAttributeFactory(allocation=nonadmin_allocation, allocation_attribute_type=public_type, value=42)
        private_type = AllocationAttributeTypeFactory(name="Purchase Order Number", is_private=True)
        AllocationAttributeFactory(allocation=nonadmin_allocation, allocation_attribute_type=private_type, value=1234)

        # Regular user: private attribute is hidden
        self.client.force_login(self.nonadmin_user)
        response = self.client.get("/api/allocations/?allocation_attributes=true", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        returned = {a["allocation_attribute_type"]: a["value"] for a in response.data[0]["allocation_attributes"]}
        self.assertIn("Core Usage (Hours)", returned)
        self.assertNotIn("Purchase Order Number", returned)

        # Superuser still sees everything
        self.client.force_login(self.admin_user)
        response = self.client.get(
            f"/api/allocations/{nonadmin_allocation.pk}/?allocation_attributes=true", format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        returned = {a["allocation_attribute_type"]: a["value"] for a in response.data["allocation_attributes"]}
        self.assertIn("Purchase Order Number", returned)

    def test_project_attributes_hide_private_from_nonadmin(self):
        """A non-superuser must not see private project attributes via the API
        (matches the project detail page)."""
        nonadmin_project = self.nonadmin_user.projectuser_set.first().project

        public_type = ProjectAttributeTypeFactory(name="Project ID", is_private=False)
        ProjectAttributeFactory(project=nonadmin_project, proj_attr_type=public_type, value="proj-42")
        private_type = ProjectAttributeTypeFactory(name="Account Number", is_private=True)
        ProjectAttributeFactory(project=nonadmin_project, proj_attr_type=private_type, value="acct-9")

        self.client.force_login(self.nonadmin_user)
        response = self.client.get("/api/projects/?project_attributes=true", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        returned = {a["proj_attr_type"]: a["value"] for a in response.data[0]["project_attributes"]}
        self.assertIn("Project ID", returned)
        self.assertNotIn("Account Number", returned)

        self.client.force_login(self.admin_user)
        response = self.client.get(f"/api/projects/{nonadmin_project.pk}/?project_attributes=true", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        returned = {a["proj_attr_type"]: a["value"] for a in response.data["project_attributes"]}
        self.assertIn("Account Number", returned)

    def test_user_api_permissions(self):
        """Test that accessing the user API view as an admin returns all
        allocations, and that accessing it as a user is forbidden"""
        # login as admin
        self.client.force_login(self.admin_user)
        response = self.client.get("/api/users/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.client.force_login(self.nonadmin_user)
        response = self.client.get("/api/users/", format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
