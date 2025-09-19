# tests/test_url_parse.py
"""
اختبارات تحليل الروابط
"""
import pytest
from app.utils.validators import (
    is_valid_url, 
    is_supported_url, 
    extract_video_id, 
    is_playlist_url
)

class TestURLParsing:
    """اختبارات تحليل وتحقق الروابط"""
    
    def test_valid_urls(self):
        """اختبار الروابط الصحيحة"""
        valid_urls = [
            \"https://www.youtube.com/watch?v=dQw4w9WgXcQ\",
            \"https://youtu.be/dQw4w9WgXcQ\",
            \"https://twitter.com/user/status/123456789\",
            \"https://www.facebook.com/video.php?v=123456789\",
            \"https://www.instagram.com/p/ABC123/\",
            \"https://www.tiktok.com/@user/video/123456789\"
        ]
        
        for url in valid_urls:
            assert is_valid_url(url), f"URL should be valid: {url}"
    
    def test_invalid_urls(self):
        """اختبار الروابط غير الصحيحة"""
        invalid_urls = [
            \"not_a_url\",
            \"http://\",
            \"https://\",
            \"ftp://example.com\",
            \"\",
            None
        ]
        
        for url in invalid_urls:
            assert not is_valid_url(url), f"URL should be invalid: {url}"
    
    def test_supported_urls(self):
        """اختبار الروابط المدعومة"""
        supported_urls = [
            \"https://www.youtube.com/watch?v=dQw4w9WgXcQ\",
            \"https://youtu.be/dQw4w9WgXcQ\",
            \"https://twitter.com/user/status/123456789\",
            \"https://x.com/user/status/123456789\",
            \"https://www.facebook.com/video.php?v=123456789\",
            \"https://www.instagram.com/p/ABC123/\",
            \"https://www.tiktok.com/@user/video/123456789\",
            \"https://www.reddit.com/r/videos/comments/abc123/\",
            \"https://vimeo.com/123456789\"
        ]
        
        for url in supported_urls:
            assert is_supported_url(url), f"URL should be supported: {url}"
    
    def test_unsupported_urls(self):
        """اختبار الروابط غير المدعومة"""
        unsupported_urls = [
            \"https://www.google.com\",
            \"https://www.example.com/video.mp4\",
            \"https://www.netflix.com/watch/123456\",
            \"https://www.amazon.com/video/123456\"
        ]
        
        for url in unsupported_urls:
            assert not is_supported_url(url), f"URL should not be supported: {url}"
    
    def test_youtube_video_id_extraction(self):
        """اختبار استخراج معرف فيديو يوتيوب"""
        test_cases = [
            (\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\", \"dQw4w9WgXcQ\"),
            (\"https://youtu.be/dQw4w9WgXcQ\", \"dQw4w9WgXcQ\"),
            (\"https://www.youtube.com/embed/dQw4w9WgXcQ\", \"dQw4w9WgXcQ\"),
            (\"https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30s\", \"dQw4w9WgXcQ\"),
            (\"https://m.youtube.com/watch?v=dQw4w9WgXcQ\", \"dQw4w9WgXcQ\")
        ]
        
        for url, expected_id in test_cases:
            video_id = extract_video_id(url)
            assert video_id == expected_id, f"Expected {expected_id}, got {video_id} for URL: {url}"
    
    def test_invalid_youtube_urls(self):
        """اختبار روابط يوتيوب غير صحيحة"""
        invalid_urls = [
            \"https://www.youtube.com/\",
            \"https://www.youtube.com/channel/UC123456\",
            \"https://www.youtube.com/user/username\",
            \"https://www.google.com\"
        ]
        
        for url in invalid_urls:
            video_id = extract_video_id(url)
            assert video_id is None, f"Should not extract video ID from: {url}"
    
    def test_playlist_detection(self):
        """اختبار اكتشاف قوائم التشغيل"""
        playlist_urls = [
            \"https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMHyzdHZo6-lmAeZqr\",
            \"https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLrAXtmRdnEQy6nuLMHyzdHZo6-lmAeZqr\",
            \"https://www.youtube.com/watch?list=PLrAXtmRdnEQy6nuLMHyzdHZo6-lmAeZqr&v=dQw4w9WgXcQ\"
        ]
        
        for url in playlist_urls:
            assert is_playlist_url(url), f"Should detect playlist: {url}"
    
    def test_non_playlist_urls(self):
        """اختبار الروابط التي ليست قوائم تشغيل"""
        non_playlist_urls = [
            \"https://www.youtube.com/watch?v=dQw4w9WgXcQ\",
            \"https://youtu.be/dQw4w9WgXcQ\",
            \"https://www.youtube.com/channel/UC123456\"
        ]
        
        for url in non_playlist_urls:
            assert not is_playlist_url(url), f"Should not detect playlist: {url}"

@pytest.mark.parametrize("url,expected", [
    (\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\", True),
    (\"https://youtu.be/dQw4w9WgXcQ\", True),
    (\"https://www.example.com\", False),
    (\"invalid_url\", False),
])
def test_url_validation_parametrized(url, expected):
    """اختبار التحقق من الروابط باستخدام parametrize"""
    assert is_valid_url(url) == expected


