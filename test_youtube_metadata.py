import os
import unittest
from unittest import mock

import youtube_uploader as yu


class DescriptionFooterTest(unittest.TestCase):
    def _desc(self, **env):
        up = yu.YouTubeUploader.__new__(yu.YouTubeUploader)
        up.uploads_today = 0
        with mock.patch.dict(os.environ, env, clear=False):
            return up._generate_metadata({'track_name': 'Beyond The Horizon'})['description']

    def test_no_links_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('DESCRIPTION_FOOTER', None)
            d = self._desc()
        self.assertNotIn('http', d)
        self.assertLess(len(d), 5000)

    def test_footer_is_added_with_newlines(self):
        d = self._desc(DESCRIPTION_FOOTER='Stream it:\\nhttps://example.com')
        self.assertIn('Stream it:\nhttps://example.com', d)


if __name__ == '__main__':
    unittest.main()
