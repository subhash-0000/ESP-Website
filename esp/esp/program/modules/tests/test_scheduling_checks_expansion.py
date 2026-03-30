"""
Additional tests for SchedulingCheckModule addressing issue #3773.

These tests expand coverage for scheduling diagnostics beyond the existing
moderator movement tests.
"""

from django.test import RequestFactory

from esp.middleware.threadlocalrequest import ThreadLocals, clear_current_request
from esp.program.modules.handlers.schedulingcheckmodule import (
    SchedulingCheckRunner,
    SchedulingCheckModule,
    RawSCFormatter,
    JSONFormatter,
)
from esp.program.tests import ProgramFrameworkTest


class SchedulingCheckRunnerBasicTests(ProgramFrameworkTest):
    """
    Basic tests for SchedulingCheckRunner diagnostics.
    Addresses issue #3773 - Add tests for Scheduling Checks Program Module.
    """

    def setUp(self, *args, **kwargs):
        kwargs.update({
            'num_timeslots': 4,
            'num_rooms': 3,
            'num_teachers': 6,
            'classes_per_teacher': 2,
            'sections_per_class': 1,
        })
        super().setUp(*args, **kwargs)

        # Set up request context for SchedulingCheckRunner
        request = RequestFactory().get('/manage/%s/scheduling_checks' % self.program.getUrlBase())
        ThreadLocals().process_request(request)

        self.timeslots = list(self.program.getTimeSlots().order_by('start'))
        self.runner = SchedulingCheckRunner(self.program, formatter=RawSCFormatter())

    def tearDown(self):
        clear_current_request()
        super().tearDown()

    def test_lunch_blocks_setup(self):
        """Test lunch blocks setup diagnostic runs without error."""
        results = self.runner.lunch_blocks_setup()
        self.assertIsNotNone(results)

    def test_classes_by_category(self):
        """Test classes by category statistics."""
        results = self.runner.classes_by_category()
        self.assertIsNotNone(results)

    def test_capacity_by_category(self):
        """Test capacity by category statistics."""
        results = self.runner.capacity_by_category()
        self.assertIsNotNone(results)

    def test_classes_by_grade(self):
        """Test classes by grade statistics."""
        results = self.runner.classes_by_grade()
        self.assertIsNotNone(results)

    def test_capacity_by_grade(self):
        """Test capacity by grade statistics."""
        results = self.runner.capacity_by_grade()
        self.assertIsNotNone(results)

    def test_all_diagnostics_returns_list(self):
        """Test all_diagnostics returns list of diagnostics."""
        diagnostics = self.runner.all_diagnostics()
        self.assertTrue(len(diagnostics) > 0)
        self.assertIsInstance(diagnostics, list)

    def test_run_diagnostics_with_specific_check(self):
        """Test running specific diagnostic."""
        results = self.runner.run_diagnostics(['lunch_blocks_setup'])
        self.assertIsNotNone(results)
        self.assertEqual(len(results), 1)


class SchedulingCheckFormatterTests(ProgramFrameworkTest):
    """Tests for SchedulingCheck formatters."""

    def test_raw_sc_formatter_format_table(self):
        """Test RawSCFormatter format_table returns list unchanged."""
        formatter = RawSCFormatter()
        test_data = [{'key': 'value'}]
        result = formatter.format_table(test_data)
        self.assertEqual(result, test_data)

    def test_raw_sc_formatter_format_list(self):
        """Test RawSCFormatter format_list returns list unchanged."""
        formatter = RawSCFormatter()
        test_data = ['item1', 'item2']
        result = formatter.format_list(test_data)
        self.assertEqual(result, test_data)

    def test_json_formatter_format_list(self):
        """Test JSONFormatter format_list produces valid JSON."""
        import json
        formatter = JSONFormatter()
        test_data = ['item1', 'item2']
        result = formatter.format_list(test_data, heading=['Items'])
        parsed = json.loads(result)
        self.assertIn('body', parsed)
        self.assertIn('headings', parsed)

    def test_json_formatter_format_table(self):
        """Test JSONFormatter format_table produces valid JSON."""
        import json
        formatter = JSONFormatter()
        test_data = [{'col1': 'val1', 'col2': 'val2'}]
        result = formatter.format_table(test_data, options={'headings': ['col1', 'col2']})
        parsed = json.loads(result)
        self.assertIn('body', parsed)
        self.assertIn('headings', parsed)


class SchedulingCheckModuleTests(ProgramFrameworkTest):
    """Tests for SchedulingCheckModule class."""

    def setUp(self):
        super().setUp(
            num_timeslots=2,
            num_rooms=2,
            num_teachers=2,
            classes_per_teacher=1,
        )
        self.module = SchedulingCheckModule(program=self.program)

    def test_module_properties(self):
        """Test module properties are correctly configured."""
        props = SchedulingCheckModule.module_properties()
        self.assertEqual(props['admin_title'], 'Scheduling Diagnostics')
        self.assertEqual(props['link_title'], 'Run Scheduling Diagnostics')
        self.assertEqual(props['module_type'], 'manage')
        self.assertEqual(props['seq'], 10)
        self.assertEqual(props['choosable'], 1)

    def test_is_step(self):
        """Test isStep returns False."""
        self.assertFalse(self.module.isStep())
