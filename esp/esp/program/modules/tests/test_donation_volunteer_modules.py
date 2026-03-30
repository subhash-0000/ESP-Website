"""
Tests for DonationModule and VolunteerSignup module handlers.
Addresses issue #3780 - Create more unit tests.

These tests cover form validation and basic module functionality.
"""

from decimal import Decimal
from unittest.mock import patch

from django.test import RequestFactory

from esp.program.modules.handlers.donationmodule import DonationForm, DonationModule
from esp.program.modules.handlers.volunteersignup import VolunteerSignup
from esp.program.tests import ProgramFrameworkTest
from esp.users.models import ESPUser, Record, RecordType


class DonationFormSimpleTests(ProgramFrameworkTest):
    """Simple tests for DonationForm that don't require complex setup."""

    def test_form_exists(self):
        """Test that DonationForm can be instantiated."""
        form = DonationForm()
        self.assertIsNotNone(form)
        self.assertIn('amount_donation', form.fields)
        self.assertIn('custom_amount', form.fields)

    def test_form_load_donation_zero(self):
        """Test form loads zero donation correctly."""
        form = DonationForm()
        form.load_donation(amount_donation_initial=0, custom_amount_initial=None)
        self.assertEqual(form.fields['amount_donation'].initial, 0)

    def test_form_load_donation_custom(self):
        """Test form loads custom donation correctly."""
        form = DonationForm()
        form.load_donation(amount_donation_initial=-1, custom_amount_initial=25.00)
        self.assertEqual(form.fields['amount_donation'].initial, -1)
        self.assertEqual(form.fields['custom_amount'].initial, 25.00)


class DonationModuleBasicTests(ProgramFrameworkTest):
    """Basic tests for DonationModule functionality."""

    def setUp(self):
        super().setUp()
        self.module = DonationModule(program=self.program)

    def test_module_properties(self):
        """Test module properties are correctly configured."""
        props = DonationModule.module_properties()
        self.assertEqual(props['admin_title'], 'Donation Module')
        self.assertEqual(props['link_title'], 'Optional Donation')
        self.assertEqual(props['module_type'], 'learn')
        self.assertEqual(props['seq'], 50)
        self.assertEqual(props['choosable'], 0)

    def test_is_step(self):
        """Test isStep returns True (these are single-step modules)."""
        # Note: DonationModule and VolunteerSignup are single-step modules
        self.assertTrue(self.module.isStep())

    def test_get_setting_default(self):
        """Test get_setting with default fallback."""
        with patch('esp.program.modules.handlers.donationmodule.Tag.getProgramTag', return_value='{}'):
            self.module.apply_settings()
            value = self.module.get_setting('donation_text', default='Default Donation')
            self.assertEqual(value, 'Donation to Learning Unlimited')


class VolunteerSignupBasicTests(ProgramFrameworkTest):
    """Basic tests for VolunteerSignup module."""

    def setUp(self):
        super().setUp()
        self.module = VolunteerSignup(program=self.program)

    def test_module_properties(self):
        """Test module properties are correctly configured."""
        props = VolunteerSignup.module_properties()
        self.assertEqual(props['admin_title'], 'Volunteer Sign-up Module')
        self.assertEqual(props['link_title'], 'Sign Up to Volunteer')
        self.assertEqual(props['module_type'], 'volunteer')
        self.assertEqual(props['seq'], 0)
        self.assertEqual(props['choosable'], 1)

    def test_get_admin_search_entry_correct(self):
        """Test get_admin_search_entry returns entry for correct tl."""
        entry = VolunteerSignup.get_admin_search_entry(
            program=self.program,
            tl='volunteer',
            view_name='signup',
            pmo=None
        )
        self.assertIsNotNone(entry)
        self.assertEqual(entry.title, 'Volunteer Signup')
        self.assertIn('volunteer', entry.keywords)

    def test_get_admin_search_entry_wrong_tl(self):
        """Test get_admin_search_entry returns None for wrong tl."""
        entry = VolunteerSignup.get_admin_search_entry(
            program=self.program,
            tl='learn',
            view_name='signup',
            pmo=None
        )
        self.assertIsNone(entry)

    def test_is_step(self):
        """Test isStep returns True (these are single-step modules)."""
        # Note: DonationModule and VolunteerSignup are single-step modules
        self.assertTrue(self.module.isStep())
