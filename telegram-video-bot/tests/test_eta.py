# tests/test_eta.py
"""
اختبارات حساب الوقت المتبقي
"""
import pytest
from app.utils.progress import calculate_eta, format_eta, ProgressTracker

class TestETA:
    """اختبارات حساب الوقت المتبقي"""
    
    def test_calculate_eta_basic(self):
        """اختبار حساب ETA الأساسي"""
        # 100 بايت تم تنزيلها من أصل 1000 بسرعة 10 بايت/ثانية
        eta = calculate_eta(100, 1000, 10)
        assert eta == 90  # (1000-100)/10 = 90 ثانية
    
    def test_calculate_eta_zero_speed(self):
        """اختبار ETA مع سرعة صفر"""
        eta = calculate_eta(100, 1000, 0)
        assert eta == 0
    
    def test_calculate_eta_completed(self):
        """اختبار ETA عند اكتمال التنزيل"""
        eta = calculate_eta(1000, 1000, 10)
        assert eta == 0
    
    def test_format_eta_seconds(self):
        """اختبار تنسيق ETA بالثواني"""
        formatted = format_eta(45)
        assert formatted == "45ث"
    
    def test_format_eta_minutes(self):
        """اختبار تنسيق ETA بالدقائق"""
        formatted = format_eta(125)  # دقيقتان و5 ثواني
        assert formatted == "02:05"
    
    def test_format_eta_hours(self):
        """اختبار تنسيق ETA بالساعات"""
        formatted = format_eta(3665)  # ساعة ودقيقة و5 ثواني
        assert formatted == "01:01:05"
    
    def test_format_eta_zero(self):
        """اختبار تنسيق ETA صفر"""
        formatted = format_eta(0)
        assert formatted == "غير معروف"
    
    def test_progress_tracker(self):
        """اختبار متتبع التقدم"""
        tracker = ProgressTracker()
        
        # محاكاة تقدم التنزيل
        progress = tracker.update(500, 1000)
        
        assert progress[\"percent\"] == 50.0
        assert progress[\"downloaded_bytes\"] == 500
        assert progress[\"total_bytes\"] == 1000
        assert \"speed\" in progress
        assert \"eta\" in progress

@pytest.fixture
def sample_progress_data():
    """بيانات تقدم عينة للاختبارات"""
    return {
        \"downloaded_bytes\": 1024 * 1024,  # 1 MB
        \"total_bytes\": 10 * 1024 * 1024,  # 10 MB
        \"speed\": 1024 * 100,  # 100 KB/s
        \"eta\": 90
    }

def test_progress_calculation(sample_progress_data):
    """اختبار حساب التقدم"""
    data = sample_progress_data
    percent = (data[\"downloaded_bytes\"] / data[\"total_bytes\"]) * 100
    assert percent == 10.0


