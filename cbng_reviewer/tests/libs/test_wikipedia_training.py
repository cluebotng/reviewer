from datetime import UTC, datetime
from unittest.mock import Mock

from django.test import SimpleTestCase

from cbng_reviewer.libs.models.edit_set import WpRevision
from cbng_reviewer.libs.wikipedia.training import WikipediaTraining
from cbng_reviewer.models import Edit


class WikipediaTrainingTestCase(SimpleTestCase):
    def setUp(self):
        self.training = WikipediaTraining()
        self.training.get_edit_metadata = Mock(return_value=("Example", "main"))
        self.training.get_page_creation_metadata = Mock(return_value=(None, None))
        self.training.get_page_first_revision_id = Mock(return_value=1)
        self.training.get_user_registration_time = Mock(return_value=None)
        self.training.get_user_edit_count = Mock(return_value=1)
        self.training._get_user_distinct_pages_count = Mock(return_value=1)
        self.training.get_user_warning_count = Mock(return_value=0)
        self.training.get_page_recent_edit_count = Mock(return_value=1)
        self.training.get_page_recent_revert_count = Mock(return_value=0)
        self.current = WpRevision(revision_id=2, timestamp=datetime(2025, 1, 2, tzinfo=UTC), user="Bob", text="After")

    def testBuildWpEditSetsPreviousUser(self):
        previous = WpRevision(revision_id=1, timestamp=datetime(2025, 1, 1, tzinfo=UTC), user="Alice", text="Before")
        self.training.get_page_revisions = Mock(return_value=(self.current, previous))

        wp_edit = self.training.build_wp_edit(Edit(id=2))

        self.assertEqual(wp_edit.prev_user, "Alice")

    def testBuildWpEditSkipsIncompletePreviousRevision(self):
        previous = WpRevision(revision_id=1, timestamp=datetime(2025, 1, 1, tzinfo=UTC), user="Alice")
        self.training.get_page_revisions = Mock(return_value=(self.current, previous))

        wp_edit = self.training.build_wp_edit(Edit(id=2))

        self.assertIsNone(wp_edit.prev_user)
