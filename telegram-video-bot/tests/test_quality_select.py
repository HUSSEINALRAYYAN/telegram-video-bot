# tests/test_quality_select.py
"""
اختبارات اختيار الجودة
"""
import pytest
from unittest.mock import Mock, AsyncMock
from app.services.downloader import DownloaderService

class TestQualitySelection:
    """اختبارات اختيار جودة الفيديو"""
    
    @pytest.fixture
    def downloader(self):
        """إنشاء مثيل من خدمة التنزيل للاختبار"""
        return DownloaderService()
    
    @pytest.fixture
    def sample_video_info(self):
        """معلومات فيديو عينة للاختبار"""
        return {
            \"title\": \"فيديو تجريبي\",
            \"uploader\": \"قناة تجريبية\",


            \"duration\": 300,  # 5 دقائق
            \"formats\": [
                {
                    \"format_id\": \"720p\",
                    \"height\": 720,
                    \"ext\": \"mp4\",
                    \"vcodec\": \"h264\",
                    \"acodec\": \"aac\",
                    \"filesize\": 50 * 1024 * 1024  # 50 MB
                },
                {
                    \"format_id\": \"480p\",
                    \"height\": 480,
                    \"ext\": \"mp4\",
                    \"vcodec\": \"h264\",
                    \"acodec\": \"aac\",
                    \"filesize\": 30 * 1024 * 1024  # 30 MB
                },
                {
                    \"format_id\": \"audio_only\",
                    \"height\": None,
                    \"ext\": \"m4a\",
                    \"vcodec\": \"none\",
                    \"acodec\": \"aac\",
                    \"filesize\": 5 * 1024 * 1024  # 5 MB
                }
            ]
        }
    
    def test_extract_video_formats(self, sample_video_info):
        """اختبار استخراج صيغ الفيديو"""
        formats = sample_video_info[\"formats\"]
        video_formats = [f for f in formats if f.get(\"vcodec\") != \"none\" and f.get(\"height\")]
        
        assert len(video_formats) == 2
        assert video_formats[0][\"height\"] == 720
        assert video_formats[1][\"height\"] == 480
    
    def test_extract_audio_formats(self, sample_video_info):
        """اختبار استخراج صيغ الصوت"""
        formats = sample_video_info[\"formats\"]
        audio_formats = [f for f in formats if f.get(\"vcodec\") == \"none\"]
        
        assert len(audio_formats) == 1
        assert audio_formats[0][\"ext\"] == \"m4a\"
    
    def test_sort_formats_by_quality(self, sample_video_info):
        """اختبار ترتيب الصيغ حسب الجودة"""
        formats = sample_video_info[\"formats\"]
        video_formats = [f for f in formats if f.get(\"vcodec\") != \"none\" and f.get(\"height\")]
        
        # ترتيب حسب الجودة (الأعلى أولاً)
        sorted_formats = sorted(video_formats, key=lambda x: x[\"height\"], reverse=True)
        
        assert sorted_formats[0][\"height\"] == 720
        assert sorted_formats[1][\"height\"] == 480
    
    def test_format_selection_by_id(self, sample_video_info):
        """اختبار اختيار الصيغة بالمعرف"""
        formats = sample_video_info[\"formats\"]
        selected_format = next((f for f in formats if f[\"format_id\"] == \"720p\"), None)
        
        assert selected_format is not None
        assert selected_format[\"height\"] == 720
        assert selected_format[\"ext\"] == \"mp4\"
    
    def test_best_quality_selection(self, sample_video_info):
        """اختبار اختيار أفضل جودة"""
        formats = sample_video_info[\"formats\"]
        video_formats = [f for f in formats if f.get(\"vcodec\") != \"none\" and f.get(\"height\")]
        
        best_format = max(video_formats, key=lambda x: x[\"height\"])
        
        assert best_format[\"height\"] == 720
        assert best_format[\"format_id\"] == \"720p\"

@pytest.mark.asyncio
async def test_video_info_extraction():
    """اختبار استخراج معلومات الفيديو"""
    downloader = DownloaderService()
    
    # محاكاة استخراج معلومات الفيديو
    with pytest.MonkeyPatch.context() as m:
        mock_extract = Mock(return_value={
            \"title\": \"فيديو تجريبي\",
            \"duration\": 300,
            \"formats\": []
        })
        m.setattr(downloader, \"_extract_info\", mock_extract)
        
        info = await downloader.get_video_info(\"https://example.com/video\")
        
        assert info is not None
        assert info[\"title\"] == \"فيديو تجريبي\"
        assert info[\"duration\"] == 300


